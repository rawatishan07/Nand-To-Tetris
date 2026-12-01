# Part C: Interactive Keyboard Rectangle (`Box.asm`)

## Personalized Geometry Calculation ($K = 53$)

Derived from Student Roll Number `2501010153` ($K = 53$):

| Parameter | Formula | Value |
| :--- | :--- | :--- |
| Starting Row | $K$ | Row `53` |
| Starting Screen Word Address | $16384 + (32 \times 53)$ | `18080` (`0x46A0`) |
| Box Height | Fixed | `20` rows (rows `53`..`72`, ending row base `18688`) |
| Box Width (pixels) | $16 \times ((53 \bmod 4) + 1) = 16 \times 2$ | `32` pixels (`2` words per row) |
| Horizontal Alignment | Left-edge aligned | Word offsets `+0` and `+1` per row |

---

## Program Architecture ([`Box.asm`](../part-c-box/Box.asm))

1. **`POLL` Loop:** Reads `KBD` (`RAM[24576]`).
   - If `KBD == 0`: jumps to `SET_WHITE` and sets variable `color = 0` (`0x0000`).
   - If `KBD != 0`: sets `color = -1` (`0xFFFF`, 16 black pixels per word).
2. **`DRAW_INIT`:** Initializes `addr = 18080` (row 53, column word 0) and `rows = 20`.
3. **`ROW_LOOP`:**
   - Exits back to `POLL` when `rows == 0`.
   - Writes `color` to `RAM[addr]` (pixels `0..15`) and `RAM[addr + 1]` (pixels `16..31`).
   - Advances `addr` to the next scanline using `M=D+M` with `D = 32` (since Hack ALU syntax requires `D+M`, not `M+D`).
   - Decrements `rows` and jumps back to `ROW_LOOP`.

Each full 20-row draw/clear pass executes in approximately `415` clock cycles.

---

## Verification & Visual Evidence

[`BoxTest.tst`](../part-c-box/BoxTest.tst) drives `Box.hack` (assembled exclusively by custom `assembler.py`) in `CPUEmulator` across three phases (`1000` cycles each):

1. **Idle (`KBD = 0`):** Box region remains cleared (`0`).
2. **Active Keypress (`KBD = 65`):** Rows `53..72` words `+0` and `+1` become `-1` (`0xFFFF`), while row `52` (`RAM[18048]`), row `73` (`RAM[18720]`), and column word `+2` (`RAM[18082]`, `RAM[18370]`, `RAM[18690]`) remain strictly `0`.
3. **Key Release (`KBD = 0`):** Box region clears cleanly back to `0`.

An additional exhaustive `96`-word dump across rows `51..74` and columns `0..3` confirmed every word inside the `20 x 2` rectangle and all surrounding boundaries.

### Captured Screenshots

- **Idle / Cleared State (`KBD = 0`):**  
  ![Idle white screen](../screenshots/box-idle-white.png)
- **Active Keypress State (`KBD = 65`):**  
  ![Active black box](../screenshots/box-active-black.png)
- **Boundary & Memory Word Verification (`Rows 51..74, Words +0..+3`):**  
  ![Boundary inspection](../screenshots/box-boundary-zoom.png)
