// l2_turn_clock_v0_4_1.hpp   (rig project, 2026-12-13)   THE TIME ARITHMETIC FOR THE LASER.   v0.4.1 = v0.4 + THE GATE + one mend (a parcel labelled by its arrival was marked READY): both found by the tests over 200 seeds. No ROS in this file, so it is tested alone.
//
// What it does. Every laser parcel of the L2 (kind 102: one turn of the fast motor, up to 300 shots) carries the L2's OWN
// measure of how long that turn took, in microseconds of true time (seen 2026-12-13: it differs from the Jetson's clock by
// one steady rate of about 0.009%, still or moving). v0.4 does not label by the L2's stamp (half speed, wandering) and not by
// the arrival (rough). It ADDS UP the turn figures into one running sum, and keeps ONE line from that sum to the Jetson's
// steady clock, laid through the EARLIEST arrivals: a parcel can only be delayed, never early.
// One constant stays in every label unseen: the smallest delay from the end of a turn to the parcel's arrival.
// A motion reading (kind 104) carries no turn figure: its L2 stamp is carried onto the same sum through the laser parcels'
// own stamps (same L2 clock), then through the same line.
// MARKS THAT ARE MINE, not ruled by the operator: every number in Params. NOT PROVEN. Not a driver.
#pragma once
#include <cstdint>
#include <cmath>
#include <deque>
#include <vector>
#include <algorithm>
namespace l2turn {
enum State { NOT_READY = 0, READY = 2 };
enum Event { NORMAL = 0, WIRE_LOSS = 2, INTERRUPTION = 4, RESTART = 5, DUPLICATE = 6, FIRST = 8, ODD_FIGURE = 9, EARLY_RESTART = 10, LATE_STEP = 11 };
struct Params {
  int seq_mod = 1024;            // the L2's running number wraps here
  int block_turns = 64;          // the earliest arrival of every this-many turns is kept (about 0.3 s)
  int window_blocks = 8;         // the line is laid through this many kept arrivals (about 2.4 s)
  int ready_blocks = 4;          // READY once this many are kept (about 1.2 s)
  double turn_min_s = 0.0040, turn_max_s = 0.0055;   // a turn figure outside this is not believed
  double gap_s = 0.25;           // an arrival gap this long is looked at as a possible interruption
  int bridge_turns = 32;         // gaps up to this many turns (about 0.15 s) are bridged by the L2's stamp; longer ones start afresh (a 300-turn bridge left labels 0.6 ms off for 2.2 s: test B2, 2026-12-13)
  double early_tol_s = 0.0003;   // a parcel this far BEFORE its label could not have arrived then
  int early_run_n = 4;           // this many in a row: the line is wrong, start afresh
  double gate_late_s = 0.0003;   // THE GATE (as in v0.3): a block whose earliest arrival is this late against the line is held back ...
  int gate_blocks = 4;           // ... unless this many in a row are late by the same amount (then the path truly moved: the line is re-laid on them)
  double gate_agree_s = 0.0003;  // "the same amount": within this of each other
  double min_step_s = 1e-6;      // a label is never earlier than the one before plus this
  int shots = 300, steps_per_turn = 600;
  int ring = 128;                // laser parcels remembered for carrying a motion reading's stamp onto the sum
};
struct Out {
  double label = 0;      // steady-clock time of the END of this parcel's turn (+ the unseen smallest delay)
  int state = NOT_READY; int event = FIRST;
  long long turn = 0;    // turns since this stretch began
  int turns = 0;         // turns since the parcel before
  double period = 0;     // this turn's length, steady seconds, as applied
  double late = 0;       // arrival minus label
  bool clamped = false;  // the never-backward rule had to act
};
class TurnClock {
 public:
  explicit TurnClock(const Params& p = Params()) : P_(p) { fresh(); }
  Out parcel(uint32_t seq, double dev, uint32_t turn_us, double arrive) {
    Out o; double fig = turn_us * 1e-6; bool odd = !(fig >= P_.turn_min_s && fig <= P_.turn_max_s);
    if (!have_) { fresh(); start(seq, dev, odd ? 0.00462 : fig, arrive); o.event = FIRST; return fill(o, arrive, 0); }
    const int ds = (int)(((long long)seq - (long long)prev_seq_) % P_.seq_mod + P_.seq_mod) % P_.seq_mod;
    const double d_dev = dev - prev_dev_, d_arr = arrive - prev_arr_;
    if (ds == 0 && d_dev == 0.0) { o.event = DUPLICATE; return fill(o, arrive, 0); }
    if (d_dev <= 0.0) { fresh(); start(seq, dev, odd ? last_fig_ : fig, arrive); o.event = RESTART; return fill(o, arrive, 0); }
    if (odd) fig = last_fig_;
    long long kd = llround(d_dev / dev_turn_); long long k = 1; int ev = odd ? ODD_FIGURE : NORMAL;
    if (ds == 1 && kd == 1) k = 1;
    else if (kd >= 1 && kd <= P_.bridge_turns && (int)(kd % P_.seq_mod) == ds) { k = kd; ev = WIRE_LOSS; }
    else { fresh(); start(seq, dev, fig, arrive); o.event = (d_arr > P_.gap_s) ? INTERRUPTION : RESTART; return fill(o, arrive, 0); }
    if (k == 1) dev_turn_ += 0.02 * (d_dev - dev_turn_);            // the L2's stamp step for one turn, followed slowly
    tau_ += (double)(k - 1) * 0.5 * (last_fig_ + fig) + fig; turn_ += k; last_fig_ = fig;
    prev_seq_ = seq; prev_dev_ = dev; prev_arr_ = arrive;
    ring_.push_back({dev, tau_}); if ((int)ring_.size() > P_.ring) ring_.pop_front();
    // the earliest arrival of this block (earliest against the line as it stands)
    const double e = arrive - A_ * tau_;
    if (!blk_have_ || e < blk_e_) { blk_e_ = e; blk_tau_ = tau_; blk_arr_ = arrive; blk_have_ = true; }
    double label = ready() ? A_ * tau_ + B_ : arrive;
    if (ready() && arrive < label - P_.early_tol_s) { if (++early_run_ >= P_.early_run_n) { fresh(); start(seq, dev, fig, arrive); o.event = EARLY_RESTART; return fill(o, arrive, 0); } }
    else early_run_ = 0;
    const bool was_ready = ready();                                 // the state belongs to the line this label was made with
    if (turn_ / P_.block_turns != blk_id_) { close_block(); blk_id_ = turn_ / P_.block_turns; if (late_step_) { ev = LATE_STEP; late_step_ = false; } }
    if (have_label_ && label < prev_label_ + P_.min_step_s) { label = prev_label_ + P_.min_step_s; o.clamped = true; }
    prev_label_ = label; have_label_ = true; o.event = ev; o.turns = (int)k; o.period = A_ * fig; o.label = label; o.state = was_ready ? READY : NOT_READY; o.turn = turn_; o.late = arrive - label; return o;
  }
  // time of shot j (0 .. shots-1) of the parcel that got label `o`. ASSUMES the parcel leaves right after its last shot (not known).
  double shot_time(const Out& o, int j) const { return o.label - (double)(P_.shots - 1 - j) * o.period / (double)P_.steps_per_turn; }
  // a motion reading's L2 stamp carried onto the sum and through the line. false while NOT_READY or with no laser parcel near.
  bool stamp_to_steady(double dev, double* t) const {
    if (!ready() || ring_.size() < 2) return false;
    double tau; const auto& b = ring_.back();
    if (dev >= b.dev) { if (dev - b.dev > 50 * dev_turn_) return false; tau = b.tau + (dev - b.dev) / dev_turn_ * last_fig_; }
    else {
      if (dev < ring_.front().dev) return false;
      size_t hi = ring_.size() - 1;
      while (hi > 1 && ring_[hi - 1].dev > dev) --hi;
      const auto& p0 = ring_[hi - 1]; const auto& p1 = ring_[hi]; tau = p0.tau + (dev - p0.dev) / (p1.dev - p0.dev) * (p1.tau - p0.tau);
    }
    *t = A_ * tau + B_; return true;
  }
  bool ready() const { return (int)pts_.size() >= P_.ready_blocks; }
  double rate() const { return A_; }
 private:
  struct RP { double dev, tau; }; struct BP { double tau, arr; };
  void fresh() { have_ = false; pts_.clear(); pend_.clear(); pend_L_.clear(); late_step_ = false; ring_.clear(); A_ = 1.0; B_ = 0; blk_have_ = false; early_run_ = 0; turn_ = 0; tau_ = 0; blk_id_ = 0; }
  void start(uint32_t seq, double dev, double fig, double arrive) { have_ = true; prev_seq_ = seq; prev_dev_ = dev; prev_arr_ = arrive; last_fig_ = fig; ring_.push_back({dev, 0.0}); }
  Out& fill(Out& o, double arrive, int k) { o.label = arrive; if (have_label_ && o.label < prev_label_ + P_.min_step_s) { o.label = prev_label_ + P_.min_step_s; o.clamped = true; } prev_label_ = o.label; have_label_ = true; o.state = NOT_READY; o.turn = turn_; o.turns = k; o.period = last_fig_; o.late = arrive - o.label; return o; }
  void close_block() {
    if (!blk_have_) return;
    blk_have_ = false; const BP p{blk_tau_, blk_arr_};
    if (ready()) {                                                  // the gate
      const double late = p.arr - (A_ * p.tau + B_);
      if (late > P_.gate_late_s) {
        pend_.push_back(p); pend_L_.push_back(late);
        if ((int)pend_.size() > P_.gate_blocks) { pend_.pop_front(); pend_L_.pop_front(); }
        if ((int)pend_.size() == P_.gate_blocks) {
          const double lo = *std::min_element(pend_L_.begin(), pend_L_.end()), hi = *std::max_element(pend_L_.begin(), pend_L_.end());
          if (hi - lo <= P_.gate_agree_s) { pts_ = pend_; pend_.clear(); pend_L_.clear(); late_step_ = true; refit(); }
        }
        return;                                                     // held back: the line stands as it was
      }
      pend_.clear(); pend_L_.clear();
    }
    pts_.push_back(p);
    if ((int)pts_.size() > P_.window_blocks) pts_.pop_front();
    refit();
  }
  void refit() {
    const int n = (int)pts_.size(); if (n < 2) return;
    double mx = 0, my = 0; for (auto& p : pts_) { mx += p.tau; my += p.arr; } mx /= n; my /= n; double sxx = 0, sxy = 0;
    for (auto& p : pts_) { sxx += (p.tau - mx) * (p.tau - mx); sxy += (p.tau - mx) * (p.arr - my); }
    double a = sxx > 0 ? sxy / sxx : 1.0; if (n < P_.ready_blocks || std::fabs(a - 1.0) > 0.002) a = (n < P_.ready_blocks) ? 1.0 : A_;   // a rate more than 0.2% from 1 is not believed
    A_ = a; B_ = my - a * mx;
  }
  Params P_; bool have_ = false; uint32_t prev_seq_ = 0; double prev_dev_ = 0, prev_arr_ = 0, last_fig_ = 0.00462, dev_turn_ = 0.00232;
  double tau_ = 0; long long turn_ = 0, blk_id_ = 0; double A_ = 1.0, B_ = 0; std::deque<BP> pts_, pend_; std::deque<double> pend_L_; bool late_step_ = false; std::deque<RP> ring_;
  bool blk_have_ = false; double blk_e_ = 0, blk_tau_ = 0, blk_arr_ = 0; int early_run_ = 0; bool have_label_ = false; double prev_label_ = 0;
};
}  // namespace l2turn
