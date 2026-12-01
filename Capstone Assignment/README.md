# Nand to Tetris — Complete Capstone Project

**Student Name:** Ishan Rawat  
**University Roll Number:** 2501010153  
**Personal Parameter ($K$):** 53 (last two digits of roll number)

## Personalized Configuration

| Parameter | Formula | Computed Value |
| :--- | :--- | :--- |
| Personal Number ($K$) | Last two digits of `2501010153` | `53` |
| Personalized Assembler Feature | $K \bmod 3 = 53 \bmod 3$ | `2` — Duplicate label definition warning |
| Box Starting Row | $K$ | Row `53` (Screen base `RAM[18080]` / `0x46A0`) |
| Box Height | Fixed | `20` screen rows (rows `53..72`) |
| Box Width | $16 \times ((K \bmod 4) + 1) = 16 \times 2$ | `32` pixels (`2` 16-bit words/row, left-aligned) |

## Repository Structure

```text
.
├── README.md
├── LICENSE
├── .gitignore
└── NAND to Tetris_Ishan_Rawat_2501010153/
    ├── 1. Theory Assignments/
    │   └── README.md
    ├── 2. Lab Assignments/
    │   └── README.md
    └── 3. Capstone Project/
        ├── academic_report.md
        └── Project Files/
            ├── README.md
            ├── part-a-computer/
            ├── part-b-assembler/
            ├── part-c-box/
            ├── screenshots/
            └── docs/
```

## Quick Navigation

- [Academic Report](NAND%20to%20Tetris_Ishan_Rawat_2501010153/3.%20Capstone%20Project/academic_report.md)
- [Capstone Project Files Overview](NAND%20to%20Tetris_Ishan_Rawat_2501010153/3.%20Capstone%20Project/Project%20Files/README.md)
- [Theory Assignments Index](NAND%20to%20Tetris_Ishan_Rawat_2501010153/1.%20Theory%20Assignments/README.md)
- [Lab Assignments Index](NAND%20to%20Tetris_Ishan_Rawat_2501010153/2.%20Lab%20Assignments/README.md)
