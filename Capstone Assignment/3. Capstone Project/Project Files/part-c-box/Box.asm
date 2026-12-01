// Box.asm — Interactive Keyboard-Controlled Rectangle
// Student: Ishan Rawat | Roll Number: 2501010153 | Personal Number K = 53
//
// Personalized Box Geometry:
//   Starting Row   = K = 53
//   Start Address  = 16384 + (32 * 53) = 18080 (0x46A0)
//   Height         = 20 screen rows (rows 53..72 inclusive; row 72 base = 18688)
//   Width          = 16 * ((53 mod 4) + 1) = 32 pixels (2 consecutive 16-bit words/row)
//   Alignment      = Left-edge aligned (word offsets +0 and +1 per scanline)
//
// Behavior:
//   Continuously polls KBD (RAM[24576]).
//   - If KBD != 0: draws solid black (-1 / 0xFFFF) across the 32x20 box.
//   - If KBD == 0: clears the 32x20 box to white (0 / 0x0000).

(POLL)
    @KBD
    D=M                 // Read keyboard register RAM[24576]
    @SET_WHITE
    D;JEQ               // If no key pressed (0), select white

    @color
    M=-1                // Key pressed: fill word = -1 (0xFFFF)
    @DRAW_INIT
    0;JMP

(SET_WHITE)
    @color
    M=0                 // Key released: fill word = 0 (0x0000)

(DRAW_INIT)
    @18080              // Screen row 53 left-edge word: 16384 + 32 * 53
    D=A
    @addr
    M=D

    @20                 // Box height = 20 rows
    D=A
    @rows
    M=D

(ROW_LOOP)
    @rows
    D=M
    @POLL
    D;JEQ               // Finished all 20 rows -> return to POLL

    @color
    D=M                 // D holds -1 (black) or 0 (white)
    @addr
    A=M
    M=D                 // Paint pixels 0..15 of current row

    @addr
    A=M+1
    M=D                 // Paint pixels 16..31 of current row

    @32
    D=A
    @addr
    M=D+M               // Advance to next screen row (+32 words)

    @rows
    M=M-1               // Decrement remaining rows
    @ROW_LOOP
    0;JMP
