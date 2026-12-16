OPENQASM 2.0;
include "qelib1.inc";
// Circuit and block: Eternity Aion Quantum Lab (Sterling Delano, founder), Dec 3, 2026.
// verified in simulation (Eternity Lab, independent simulators); not externally checked
// This is the true Dec 1 A1 block (41 ccx + 19 cx + 8 x). The earlier file qasm/a1_dec1_block.qasm was mislabeled (a build bug applied the RTOF substitution in nct mode) and is kept unchanged.
// TRUE Dec 1 A1 block (41 Toffoli + 19 CX + 8 X), every Toffoli as ccx, no relative-phase substitution. Replaces the mislabeled a1_dec1_block.qasm (kept unchanged). 6 lines: val0..val4 (value, little-endian) and ctrl (line 5).
// No helper qubits. Source: Dec 1 A1 best_circuit in
// /workspace/eternity-qjr/research/shor21_2026-12-01/data/s4_dontcare_search_run1.json
// sha256 0fd74ae8fbbd88b981df155eab92ee145431cdf17641174cd60947db6d6709c7.
// x16 is this block reversed (X, CX, CCX are self-inverse, so reverse = inverse).
// Undo pairs present (NCT indices, here still plain ccx): 13/16, 39/48, 56/58, 64/66.
qreg val0[1];
qreg val1[1];
qreg val2[1];
qreg val3[1];
qreg val4[1];
qreg ctrl[1];
cx val3, val2;
cx ctrl, val0;
ccx ctrl, val4, val2;
cx val3, ctrl;
ccx ctrl, val2, val4;
cx val3, ctrl;
ccx ctrl, val4, val2;
x val4;
ccx val3, val2, val0;
cx ctrl, val3;
ccx ctrl, val0, val2;
ccx val3, val2, val0;
cx ctrl, val3;
ccx val2, val0, val4;
ccx val4, val3, val1;
ccx ctrl, val1, val3;
ccx val2, val0, val4;
cx val3, val4;
x val2;
cx ctrl, val2;
x val4;
ccx ctrl, val3, val0;
ccx val4, val3, val1;
ccx val3, val2, val4;
ccx ctrl, val1, val2;
cx val2, val3;
ccx val3, val0, val4;
cx val2, val3;
ccx ctrl, val1, val3;
ccx ctrl, val3, val0;
ccx val3, val0, val2;
ccx ctrl, val1, val0;
ccx val2, val0, val4;
cx val3, val0;
cx val4, ctrl;
ccx ctrl, val0, val2;
cx val4, ctrl;
cx val3, val4;
ccx val3, val2, val0;
ccx ctrl, val1, val3;
cx val3, val4;
ccx val3, val2, val0;
ccx val4, val0, val2;
ccx ctrl, val1, val0;
ccx val3, val0, val2;
ccx val3, val2, val0;
cx val3, val4;
x val2;
ccx ctrl, val1, val3;
ccx val3, val0, val1;
ccx ctrl, val1, val0;
cx val3, val4;
ccx val2, val0, val1;
ccx val3, val1, val0;
cx val2, val1;
x val3;
ccx val3, val2, ctrl;
ccx ctrl, val0, val1;
ccx val3, val2, ctrl;
x val3;
ccx val3, val1, val0;
ccx val4, val0, val1;
cx val2, val1;
x val3;
ccx ctrl, val3, val4;
ccx val4, val0, val1;
ccx ctrl, val3, val4;
x val3;
