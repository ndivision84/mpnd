#!/usr/bin/env python3
"""patch_125_2600_title_gameover.py — блок-комментарии для Title Screen, Game Over, Joystick."""
from pathlib import Path
import sys

BANK1 = Path("tools/atari2600/rebuild/bank1.asm")
BANK0 = Path("tools/atari2600/rebuild/bank0.asm")
MARKER = "СЕССИЯ 32: TITLE / GAME OVER / JOYSTICK"

# ============================================================================
# BANK 1: TITLE SCREEN, GAMEPLAY SETUP, GAME OVER
# ============================================================================
BANK1_BLOCKS = {
    "LF7E6:": """
; ============================================================================
; LF7E6 — TITLE SCREEN (отрисовка стартового экрана)
; Назначение: рисует "MOON PATROL" и заставку.
; Вход:  $AD (Game State, бит 6 = 0 → Title Screen).
; Действие: LDX #$05, LDY #$0C → цикл: LDA LFB58,X → STA $84,Y
;           (копирование шрифта M-O-O-N в буфер отрисовки).
;           JSR LFD4D (Core Kernel) → LDA #$AA → STA $82.
; Выход: Шрифт "MOON" отрисован, переход к ожиданию нажатия кнопки.
; ============================================================================
""",
    "LF859:": """
; ============================================================================
; LF859 — GAMEPLAY SETUP (переход из Title Screen в игру)
; Назначение: инициализация геймплея после нажатия Fire / Select.
; Вход:  $AD (Game State, бит 6 = 1 → Gameplay).
; Действие: JSR LFD4D (Core Kernel) → LDA #$04 → STA $80.
;           BIT $AD → BPL (если бит 7 = 0 → LF892).
;           Инициализация спрайтов: $8E, $8A, $88, $86 = $4F.
;           Проверка $F9 (BIT #$20) → выбор $8C (LDY #$C4 или #$BF).
; Выход: спрайты позиционированы, игра начинается.
; ============================================================================
""",
    "LF9A4:": """
; ============================================================================
; LF9A4 — GAME OVER EXIT (выход при Game Over)
; Назначение: обработка окончания игры (все жизни потеряны).
; Вход:  $AD (Game State, бит 7 = 1 → Game Over).
; Действие: LDA #$80 → JMP LFFF2 (switch на Bank 0).
; Выход: управление передаётся в Bank 0 для отображения Game Over.
; ============================================================================
""",
}

# ============================================================================
# BANK 0: JOYSTICK (SWCHA)
# ============================================================================
BANK0_BLOCKS = {
    "LD271:": """
; ============================================================================
; LD271 — JOYSTICK INPUT (чтение SWCHA)
; Назначение: обработка джойстика (влево/вправо/вверх).
; Вход:  SWCHA ($0280) — состояние джойстика.
; Действие: LDA $D6 → BNE LD2AC (если таймер не 0 → пропуск).
;           LDA SWCHA → BIT $EE → BVS (проверка бита).
;           LSR×4 → EOR #$0F → STA $81 (индекс направления).
; Выход: $81 обновлён (направление джойстика).
; ============================================================================
""",
}

def apply_blocks(file_path: Path, blocks: dict, part_name: str) -> int:
    if not file_path.is_file():
        print(f"SKIP: {file_path} не найден")
        return 0
    lines = file_path.read_text(encoding="utf-8").split("\n")
    result = []
    count = 0

    for line in lines:
        matched = None
        for label in blocks:
            if line.startswith(label):
                matched = label
                break
        if matched:
            comment = blocks[matched]
            # Проверяем, нет ли уже этого блока
            if comment.strip() not in "\n".join(result[-10:]):
                result.append(comment.strip())
                count += 1
                print(f"  OK: {matched}")
        result.append(line)

    file_path.write_text("\n".join(result) + "\n", encoding="utf-8")
    print(f"  {part_name}: добавлено {count} блоков")
    return count

def main() -> int:
    print(f"=== {MARKER} ===")
    total = 0
    total += apply_blocks(BANK1, BANK1_BLOCKS, "Bank 1 (Title/GameOver)")
    total += apply_blocks(BANK0, BANK0_BLOCKS, "Bank 0 (Joystick)")

    # Маркер в оба файла
    for f in [BANK0, BANK1]:
        if f.is_file():
            text = f.read_text(encoding="utf-8")
            if MARKER not in text:
                text = text.replace(
                    "; Command Line:",
                    f"; {MARKER}\n; Command Line:",
                    1
                )
                f.write_text(text, encoding="utf-8")

    print(f"\nИТОГО: добавлено {total} блок-комментариев")
    return 0

if __name__ == "__main__":
    sys.exit(main())
