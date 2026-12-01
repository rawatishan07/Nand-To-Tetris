// Automated CPUEmulator Verification Script for Box.hack (K = 53)
// Validates:
//   1. Idle state (KBD=0): box region stays cleared (0).
//   2. Keypress state (KBD=65): rows 53..72, cols 0..1 (32px) filled with -1;
//      adjacent row 52, row 73, and col 2 remain strictly 0.
//   3. Key release (KBD=0): box region clears back to 0.

load Box.hack,
output-file Box.out,
compare-to BoxTest.cmp,
output-list RAM[24576]%D1.6.1 RAM[18048]%D1.6.1 RAM[18080]%D1.6.1 RAM[18081]%D1.6.1 RAM[18082]%D1.6.1 RAM[18368]%D1.6.1 RAM[18369]%D1.6.1 RAM[18370]%D1.6.1 RAM[18688]%D1.6.1 RAM[18689]%D1.6.1 RAM[18690]%D1.6.1 RAM[18720]%D1.6.1;

// Phase 1: Idle state (KBD = 0)
set RAM[24576] 0,
repeat 1000 {
    ticktock;
}
output;

// Phase 2: Active keypress (KBD = 65, 'A')
set RAM[24576] 65,
repeat 1000 {
    ticktock;
}
output;

// Phase 3: Key released (KBD = 0)
set RAM[24576] 0,
repeat 1000 {
    ticktock;
}
output;
