#!/usr/bin/env python3
# Tests for capture_raw.sh v1.1 against a stand-in ros2 (sandbox only). Usage: python3 run_tests_capture.py [script] [-v]
import os, subprocess, signal, time, tempfile, shutil, glob, sys
HERE = os.path.dirname(os.path.abspath(__file__))
args = [x for x in sys.argv[1:] if not x.startswith('-')]
SCRIPT = os.path.abspath(args[0]) if args else os.path.join(HERE, '..', 'capture_raw.sh')
ALL = "/unilidar/cloud /unilidar/imu /camera/image_raw/compressed"; LOCK = '/tmp/point_lio_capture.lock'; RESULT = '/tmp/capture_last_result.txt'
results = []
ONLY = [x for x in os.environ.get('ONLY', '').split(',') if x]

def mkhome():
    home = tempfile.mkdtemp(prefix='h_'); os.makedirs(home + '/Desktop'); os.makedirs(home + '/ros2_ws/install'); os.makedirs(home + '/bin')
    open(home + '/ros2_ws/install/setup.bash', 'w').write('# fake\n'); shutil.copy(os.path.join(HERE, 'fake_ros2'), home + '/bin/ros2')
    return home

class Cap:
    def __init__(self, home, env, stdin='null'):
        self.log = tempfile.NamedTemporaryFile('w+', delete=False, suffix='.log', dir=home)
        self.p = subprocess.Popen(['bash', SCRIPT], env=env, stdin=(subprocess.PIPE if stdin == 'pipe' else subprocess.DEVNULL),
                                  stdout=self.log, stderr=subprocess.STDOUT, start_new_session=True,
                                  preexec_fn=lambda: signal.signal(signal.SIGINT, signal.SIG_DFL))   # as in a terminal, whatever started this harness
    def out(self): return open(self.log.name).read()
    def wait_for(self, text, t=60):
        end = time.time() + t
        while time.time() < end:
            if text in self.out(): return True
            if self.p.poll() is not None: return text in self.out()
            time.sleep(0.1)
        return False
    def finish(self, t=90):
        try: self.p.wait(timeout=t)
        except subprocess.TimeoutExpired:
            os.killpg(self.p.pid, signal.SIGKILL); self.p.wait(); subprocess.run(['pkill', '-9', '-f', '/bin/ros2 bag record']); return None
        return self.p.returncode

def run(name, up=ALL, rec='ok', counts='720 15000 1811', info='ok', cam='steady', storage='ok', dur='60.0', stop='INT', stop_when='MOVE NOW', stop_delay=0.5,
        precreate=False, expect_rc=0, must=(), mustnot=(), bag_expected=True, still='2', pause='1', stdin='null', scenario=None, lock_pre=None, stopwait=None, expect_res=None):
    if ONLY and name.split()[0] not in ONLY: return ''
    home = mkhome()
    env = dict(os.environ, HOME=home, PATH=home + '/bin:' + os.environ['PATH'], FAKE_UP=up, FAKE_REC=rec, FAKE_COUNTS=counts, FAKE_INFO=info,
               FAKE_CAM=cam, FAKE_STORAGE=storage, FAKE_DUR=dur)
    if still: env['CAPTURE_STILL_S'] = still
    if pause: env['CAPTURE_PAUSE_S'] = pause
    if stopwait: env['CAPTURE_STOP_WAIT_S'] = stopwait
    shutil.rmtree(LOCK, ignore_errors=True)
    if os.path.exists(RESULT): os.remove(RESULT)
    if lock_pre: lock_pre()
    if precreate:
        t = time.time()
        for k in range(0, 6): os.makedirs(home + '/Desktop/fusioncap_' + time.strftime('%H%M%S', time.localtime(t + k)), exist_ok=True)
    c = Cap(home, env, stdin); extra = True; note = ''; t0 = time.time()
    if scenario:
        try: extra, note = scenario(c, home, env)
        except Exception as e: extra, note = False, 'scenario could not be carried out: %r' % (e,)
    elif stop:
        if stop_when and c.wait_for(stop_when):
            time.sleep(stop_delay)
            if stop == 'INT': os.killpg(c.p.pid, signal.SIGINT)                     # Ctrl-C in the window: the script AND whatever it is waiting on
            else:                                                                   # another script, by the lock
                try: os.kill(int(open(LOCK + '/pid').read()), signal.SIGINT if stop == 'LOCKPID' else signal.SIGTERM)
                except (OSError, ValueError): extra = False; note = 'the lock names no process: another script cannot end this capture'
    rc = c.finish(45 if 'v1' in SCRIPT else 90); out = c.out() if rc is not None else c.out() + '\n(TIMEOUT - killed)'
    took = time.time() - t0
    res = open(RESULT).read() if os.path.exists(RESULT) else ''
    if expect_res is not None and not res.startswith(expect_res): extra = False; note += ' verdict file=%r' % res[:60]
    bags = [d for d in glob.glob(home + '/Desktop/fusioncap_*') if os.listdir(d)]
    left = subprocess.run(['pgrep', '-f', home + '/bin/ros2'], capture_output=True, text=True).stdout.strip()
    ok = (rc == expect_rc) and all(m in out for m in must) and not any(m in out for m in mustnot) and (bool(bags) == bag_expected) \
        and not os.path.exists(LOCK) and not left and bool(extra)
    results.append((name, ok)); print(('PASS ' if ok else 'FAIL ') + name + f'   rc={rc} bag={bool(bags)} leftover={bool(left)} {took:.0f}s {note}', flush=True)
    if not ok or '-v' in sys.argv: print('   | ' + out.replace('\n', '\n   | '))
    subprocess.run(['pkill', '-f', home + '/bin/ros2']); shutil.rmtree(home, ignore_errors=True); shutil.rmtree(LOCK, ignore_errors=True)
    return out

OKMUST = ('STOP 4/4: SUCCESS', 'storage_identifier: present', 'camera over its own span', 'photos arrived steadily', '~/resolve_pointlio_v2.sh')
o1 = run('1 full run with the real 15 s still, Ctrl-C after it', still=None, must=OKMUST + ('MOVE NOW', '12.0 Hz', '250.0 Hz', '30.2 Hz', 'still... 15', 'CAPTURE button'), mustnot=('LOW', 'WITH A WARNING', 'DID NOT', 'EMPTY'), expect_res='SUCCESS   (1811 photos, 60.0 s')
run('2a Ctrl-C while the recorder is starting still stops cleanly', stop_when='Recording 3 raw topics', stop_delay=1.0, still='6', must=('STOP 4/4: SUCCESS',), mustnot=('MOVE NOW',), expect_res='SUCCESS')
run('2b Ctrl-C during the countdown still stops cleanly', stop_when='still...', stop_delay=1.5, still='8', must=('STOP 4/4: SUCCESS', 'still...'), mustnot=('MOVE NOW',))
run('2c Ctrl-C during pre-flight: no bag, lock released', stop_when='Pre-flight 3/3', stop_delay=0.5, expect_rc=130, bag_expected=False, must=('Stopped before recording began',), mustnot=('Recording 3',), expect_res='NOTHING CAPTURED: stopped')
run('2d stop from another script during pre-flight (SIGTERM): no bag, lock released', stop='TERM', stop_when='Pre-flight 2/3', stop_delay=0.0, expect_rc=130, bag_expected=False, must=('Stopped before recording began',), mustnot=('Recording 3',), expect_res='NOTHING CAPTURED: stopped')
run('3 LiDAR not publishing -> nothing captured', up="/unilidar/imu /camera/image_raw/compressed", stop=None, expect_rc=1, must=('NOT publishing', 'nothing captured'), bag_expected=False, expect_res='NOTHING CAPTURED: /unilidar/cloud')
run('4 IMU not publishing -> nothing captured', up="/unilidar/cloud /camera/image_raw/compressed", stop=None, expect_rc=1, must=('/unilidar/imu is NOT publishing',), bag_expected=False)
run('5 camera silent -> camera gate', up="/unilidar/cloud /unilidar/imu", stop=None, expect_rc=1, must=('CAMERA GATE FAILED',), bag_expected=False, expect_res='NOTHING CAPTURED: CAMERA GATE')

def second_refused(c, home, env):
    if not c.wait_for('MOVE NOW'): return False, 'first never ran'
    q = subprocess.run(['bash', SCRIPT], env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True)
    kept = os.path.exists(LOCK + '/pid') and open(LOCK + '/pid').read().strip() == str(c.p.pid)      # the refused one must not take the lock away
    alive = c.p.poll() is None
    os.kill(c.p.pid, signal.SIGINT)
    return (q.returncode == 1 and 'ALREADY RUNNING' in q.stdout and kept and alive), f'second rc={q.returncode} lock kept={kept}'
run('6 second instance refused; the first keeps its lock and finishes', scenario=second_refused, must=('STOP 4/4: SUCCESS',))
run('7 recorder does not start', rec='nostart', stop=None, expect_rc=1, must=('recorder did not start', 'Nothing captured'), mustnot=('MOVE NOW',), bag_expected=False, expect_res='NOTHING CAPTURED')
run('8 bag not finalized', rec='nofinalize', expect_rc=1, must=('BAG NOT FINALIZED', 'ros2 bag reindex'), mustnot=('SUCCESS',), expect_res='FAILED: BAG NOT FINALIZED')
run('9 empty camera stream', counts='240 5020 0', expect_rc=1, must=('a stream is EMPTY',), mustnot=('SUCCESS',), expect_res='FAILED: a stream is EMPTY')
run('10 low camera rate is flagged but kept', counts='240 5020 200', must=('LOW', 'STOP 4/4: SUCCESS'), expect_res='SUCCESS')
run('11 unreadable bag info -> not verified', info='garbage', expect_rc=1, must=('NOT VERIFIED',), mustnot=('SUCCESS',), expect_res='FAILED: BAG WRITTEN')
run('12 existing capture name refused', precreate=True, stop=None, expect_rc=1, must=('already exists',), bag_expected=False)
# ---- new in v1.1 ----
run('2e stop in the recorder\'s first second, recorder misses it: signal repeated, bag closed', rec='slowstart', stop_when='Recording 3 raw topics', stop_delay=0.3, still='6', must=('STOP 4/4: SUCCESS',), mustnot=('MOVE NOW', 'NOT stopped'))
run('2f recorder never stops: ended after the limit, reported, nothing left running', rec='hang', expect_rc=1, stopwait='5', must=('has NOT stopped after 5 s', 'BAG NOT FINALIZED'), mustnot=('SUCCESS',), expect_res='FAILED: BAG NOT FINALIZED')
run('2g a slow close (3 s) after a long take gets ONE signal only', rec='once', still='7', must=('STOP 4/4: SUCCESS',))
run('13 ended by ANOTHER script with SIGINT (signal to the process named in the lock)', stop='LOCKPID', must=OKMUST, expect_res='SUCCESS')
run('14 ended by ANOTHER script with SIGTERM (what the CAPTURE button and STOP RIG send)', stop='TERM', must=OKMUST, expect_res='SUCCESS')

def lock_freed_early(c, home, env):
    if not c.wait_for('MOVE NOW'): return False, 'never ran'
    os.kill(c.p.pid, signal.SIGINT)
    if not c.wait_for('STOP 2/4'): return False, 'no stop'
    freed = not os.path.exists(LOCK); showing = c.p.poll() is None
    c.wait_for('Done. Press Enter'); showing = showing and c.p.poll() is None            # the first window is still up, waiting
    time.sleep(1.1)                                                                       # a new second = a new capture name
    c2 = Cap(home, env); ok2 = c2.wait_for('MOVE NOW'); os.kill(c2.p.pid, signal.SIGINT); rc2 = c2.finish()
    ok2 = ok2 and rc2 == 0 and 'STOP 4/4: SUCCESS' in c2.out()
    return (freed and showing and ok2), f'lock freed at bag close={freed} first window still showing={showing} second capture ok={ok2}'
run('15 lock is freed when the bag closes; a second capture runs while the first still shows its report', scenario=lock_freed_early, stdin='pipe', pause='25', must=('STOP 4/4: SUCCESS',))

def no_enter(c, home, env):
    if not c.wait_for('MOVE NOW'): return False, 'never ran'
    os.kill(c.p.pid, signal.SIGINT)
    if not c.wait_for('Done. Press Enter'): return False, 'no closing prompt'
    t = time.time(); time.sleep(2.0); held = c.p.poll() is None                           # it does wait ...
    rc = c.finish(20); dt = time.time() - t                                               # ... and then gives up alone
    return (held and rc == 0 and 4.0 < dt < 9.0), f'waited {dt:.1f} s with nobody pressing Enter (set to 5), then closed'
run('16 nobody presses Enter after a good capture: the window closes by itself', scenario=no_enter, stdin='pipe', pause='5', must=('closes by itself in 5 s',))

def no_enter_fail(c, home, env):
    if not c.wait_for('nothing captured'): return False, 'no failure'
    t = time.time(); freed = not os.path.exists(LOCK); rc = c.finish(20); dt = time.time() - t
    return (freed and rc == 1 and 2.0 < dt < 8.0), f'lock freed before the wait={freed}, closed alone after {dt:.1f} s'
run('17 nobody presses Enter after a FAILURE: lock freed at once, window closes by itself', up="/unilidar/imu", stop=None, scenario=no_enter_fail, stdin='pipe', pause='4', expect_rc=1, bag_expected=False)

def stale():
    os.makedirs(LOCK); p = subprocess.Popen(['true']); p.wait(); open(LOCK + '/pid', 'w').write(str(p.pid))
run('18 lock left by a capture that died: cleared, capture proceeds', lock_pre=stale, must=OKMUST + ('no longer running',))

def held_by_live(c, home, env):
    rc = c.finish(20); kept = os.path.isdir(LOCK); shutil.rmtree(LOCK, ignore_errors=True)
    return (rc == 1 and kept), f'lock left alone={kept}'
def live(): os.makedirs(LOCK); open(LOCK + '/pid', 'w').write(str(os.getpid()))
run('19 lock held by a live process: refused, lock left alone', lock_pre=live, scenario=held_by_live, expect_rc=1, must=('ALREADY RUNNING',), bag_expected=False)
def bare(): os.makedirs(LOCK)
run('20 lock with no process number (a v1 capture is running): refused, lock left alone', lock_pre=bare, scenario=held_by_live, expect_rc=1, must=('ALREADY RUNNING',), bag_expected=False)
run('21 storage_identifier empty: warned, with the one-line fix', storage='empty', must=('storage_identifier is EMPTY', "sed -i 's/storage_identifier:.*/storage_identifier: sqlite3/'", 'SUCCESS, WITH A WARNING'), mustnot=('storage_identifier: present',), expect_res='SUCCESS, WITH A WARNING: storage_identifier empty')
run('22 camera fell behind for 4 s and caught up: warned', cam='gap', must=('PHOTOS DID NOT ARRIVE STEADILY', 'SUCCESS, WITH A WARNING', 'between +2', 'clap.py'), mustnot=('photos arrived steadily',), expect_res='SUCCESS, WITH A WARNING: photos did not arrive steadily')
o23 = run('23 the REAL arrival times of fusioncap_125927: warned', cam=os.path.join(HERE, 'arr_125927.npy'), counts='1404 29271 3584', dur='116.6', must=('PHOTOS DID NOT ARRIVE STEADILY', 'SUCCESS, WITH A WARNING', '3584 photos'), mustnot=('photos arrived steadily',), expect_res='SUCCESS, WITH A WARNING: photos did not arrive steadily (+29 s to +88 s)   (3584 photos')
n = sum(ok for _, ok in results); print(f'{n} of {len(results)} passed' + (' -> TEST PASS' if n == len(results) else ' -> TEST FAIL'))
if ONLY: sys.exit(0)
print('\n--- closing report of case 1 (a steady capture) ---'); print(o1[o1.find('=== STOP 1/4'):])
print('--- closing report of case 23 (the real arrival times of 125927) ---'); print(o23[o23.find('=== STOP 3/4'):])
