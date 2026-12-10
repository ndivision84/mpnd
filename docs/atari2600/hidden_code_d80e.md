# Скрытый код LD80E (Bank 0)

Этот блок был ошибочно помечен Distella как `.byte` (данные),
потому что не удалось отследить косвенный переход `JMP.ind ($0080)` из `LD7FB`.

**Дизассемблировано через radare2** (рекурсивный анализ).

## Структура блока

- **Адрес:** `$D80E` – `$DBAB` (~926 байт)
- **Назначение:** Game Loop / VBLANK Update (обработка ввода, скроллинг, коллизии, обновление объектов).

## Код

```assembly
       LDA $F6
       BMI LD87B
       LDA $F5
       TAX
       AND #$7F
       STA $F5
       TXA
       AND #$80
       LSR 0xce
       ROR 0xcf
       ROR
       STA $80
       AND #$40
       BEQ LD873
       DEC 0xca
       LDY $D4
       BPL LD873
       LDA $CA
       TAX
       ORA #$80
       CMP $D4
       BNE LD873
       LDA $A1,X
       STA $81
       LDA $94
       CMP #$FF
       BEQ LD86B
       AND #$F8
       SEC
       SBC $D7
       STA $82
       LDA $94
       AND #$07
       TAX
       LDY LDD58,X
       DEY
       ASL
       ASL
       TAX
LD853:
       LDA LDD72,X
       ASL
       ASL
       ASL
       ADC $82
       ADC #$05
       CMP $81
       BCC LD867
       SBC #$0D
       CMP $81
       BCC LD86F
LD867:
       INX
       DEY
       BPL LD853
LD86B:
       LDA $81
       STA $D8
LD86F:
       LDY #$00
       STY $D4
LD873:
       LDA $80
       AND #$80
       ORA $F5
       STA $F5
LD87B:
       ASL 0xd1
       ROL 0xd0
       BCC LD887
       DEC 0xcb
       LDA #$FF
       STA $8C
LD887:
       JMP LD8C0
       LDA $C8
       BMI LD896
       DEC 0x9a
       BNE LD896
       LDA #$A0
       STA $9A
LD896:
       LDA $D7
       CMP #$06
       BCS LD8C0
       LDA $97
       AND #$80
       BEQ LD8C0
       LDX #$05
LD8A4:
       LDA $FA,X
       AND #$20
       BNE LD8BA
       LDA $FA,X
       AND #$03
       ORA #$80
       LDY $9B,X
       CPY #$50
       BCS LD8B8
       ORA #$04
LD8B8:
       STA $FA,X
LD8BA:
       DEX
       BPL LD8A4
       INX
       STX $D2
LD8C0:
       LDA $AD
       BMI LD8D8
       LDX $CA
       BIT $F9
       BPL LD8D0
       CPX #$01
       BCC LD8DF
       BCS LD8D8
LD8D0:
       LDA $EE
       BPL LD8DB
       CPX #$03
       BCC LD8DF
LD8D8:
       JMP LDAFC
LD8DB:
       CPX #$02
       BCS LD8D8
LD8DF:
       JSR LDBAC
       AND #$07
       CMP #$05
       BCC LD8EA
       SBC #$05
LD8EA:
       TAX
       STX $80
       LDA $FA,X
       TAY
       AND #$E8
       BNE LD8D8
       TYA
       AND #$03
       STA $83
       BEQ LD907
       CMP #$03
       BEQ LD8D8
       LDA $9B,X
       CMP #$64
       BCS LD8D8
       BCC LD917
LD907:
       LDA $9B,X
       CMP #$74
       BCS LD8D8
       CMP #$50
       BCC LD8D8
       LDA $D8
       ORA $D4
       BNE LD8D8
LD917:
       TYA
       AND #$04
       LSR
       LSR
       STA $81
       TXA
       ASL
       ADC $81
       TAY
       LSR
       LSR
       LSR
       TAX
       LDA $CE,X
       AND LDD20,Y
       BNE LD98C
       LDA $CE,X
       ORA LDD20,Y
       STA $CE,X
       LDA $CE
       STA $82
       LDA $CF
       STA $81
       LDX #$00
       LDA LDD40,Y
       TAY
       BEQ LD94F
LD945:
       ROL 0x81
       ROL 0x82
       BCC LD94C
       INX
LD94C:
       DEY
       BNE LD945
LD94F:
       STX $82
       CPX #$02
       BEQ LD964
       LDX #$02
       LDY #$01
LD959:
       LDA $89,Y
       STA $89,X
       DEY
       DEX
       CPX $82
       BNE LD959
LD964:
       LDX $80
       LDA $9B,X
       CLC
       ADC #$04
       LDX $82
       STA $89,X
       INC 0xca
       LDY $83
       BNE LD980
       LDY $D4
       BMI LD980
       TXA
       ORA #$80
       STA $D4
       BMI LD98C
LD980:
       LDA $D4
       BPL LD98C
       AND #$7F
       CMP $82
       BCC LD98C
       INC 0xd4
LD98C:
       JMP LDAFC
       LDX #$03
LD991:
       LDA $CE,X
       STA $80,X
       DEX
       BPL LD991
       STX $84
       STX $85
       LDY #$00
LD99E:
       ASL 0x81
       ROL 0x80
       BCC LD9AA
       INC 0x84
       LDX $84
       STY $A1,X
LD9AA:
       ASL 0x83
       ROL 0x82
       BCC LD9B6
       INC 0x85
       LDX $85
       STY $A4,X
LD9B6:
       INY
       CPY #$10
       BCC LD99E
LD9BB:
       LDX $84
       BMI LD98C
       LDY $85
       BMI LD98C
       LDA $A1,X
       CMP $A4,Y
       BCC LD9DA
       BEQ LD9DF
       SBC #$01
       CMP $A4,Y
       BEQ LD9DF
       BCC LD9DA
       DEC 0x84
       JMP LD9BB
LD9DA:
       DEC 0x85
       JMP LD9BB
LD9DF:
       LDA $89,X
       SEC
       SBC $8C,Y
       BEQ LD9EF
       CMP #$01
       BEQ LD9EF
       CMP #$FF
       BNE LD9DA
LD9EF:
       LDA #$FF
       STA $89,X
       STA $8C,Y
       LDA $A1,X
       TAY
       LSR
       LSR
       LSR
       TAX
       LDA LDD99,Y
       EOR #$FF
       AND $CE,X
       STA $CE,X
       LDX $85
       LDA $A4,X
       TAY
       LSR
       LSR
       LSR
       TAX
       LDA LDD99,Y
       EOR #$FF
       AND $D0,X
       STA $D0,X
       DEC 0x84
       DEC 0xca
       DEC 0xcb
       BPL LD9DA
       LDX #$FF
       STX $81
       STX $80
       INX
       STX $86
       LDA $D0
       STA $82
       ASL
       ASL
       ASL
       ASL
       STA $83
       LDA $D1
       STA $84
LDA37:
       LDX #$03
LDA39:
       STX $85
       LDA $86
       LSR
       TAX
       ASL 0x82,x
       INC 0x81
       BCC LDAB2
       INC 0x80
       LDA #$FE
       STA $90
       LDX $86
LDA4D:
       LDA $FA,X
       AND #$03
       CMP #$03
       BEQ LDAA9
       LDY $81
       LDA $C2,X
       CMP LDD8D,Y
       BCS LDA67
       ADC #$09
       CMP LDD8D,Y
       BCC LDAA9
       BCS LDA6D
LDA67:
       INY
       CMP LDD8D,Y
       BCS LDAA9
LDA6D:
       LDY $80
       LDA $9B,X
       CMP $8C,Y
       BEQ LDA7F
       BCS LDAA9
       ADC #$09
       CMP $8C,Y
       BCC LDAA9
LDA7F:
       LDA #$FF
       STA $8C,Y
       LDA #$03
       JSR LDCB3
       LDA #$03
       AND $FA,X
       TAY
       LDA LDD77,Y
       JSR LDBCC
       LDA #$2B
       STA $FA,X
       DEC 0xcb
       TXA
       LSR
       LSR
       TAX
       LDY $81
       LDA LDD99,Y
       EOR #$FF
       AND $D0,X
       STA $D0,X
LDAA9:
       INC 0x90
       BEQ LDAB2
       LDX $86
       INX
       BPL LDA4D
LDAB2:
       LDX $85
       DEX
       BMI LDABA
       JMP LDA39
LDABA:
       LDX $86
       INX
       INX
       STX $86
       CPX #$06
       BCS LDAC7
       JMP LDA37
LDAC7:
       BIT $C8
       BMI LDAFC
       LDY #$00
       LDA $F5
       BPL LDAE5
       INY
       LDA $D6
       CMP #$07
       BCS LDAE5
       JSR LDBEE
       BPL LDAE5
       LDA $F5
       AND #$7F
       STA $F5
       BPL LDAFA
LDAE5:
       LDA $CF
       LSR
       BCC LDAFC
       INY
       LDA $D6
       BEQ LDAFC
       JSR LDBEE
       BPL LDAFC
       LDA $CF
       AND #$FE
       STA $CF
LDAFA:
       DEC 0xca
LDAFC:
       LDX #$00
       LDY #$FF
LDB00:
       LDA $89,X
       BMI LDB08
       INY
       STA $A1,Y
LDB08:
       INX
       CPX #$03
       BNE LDB0F
       LDY #$02
LDB0F:
       CPX #$07
       BCC LDB00
       LDA $97
       AND #$10
       BEQ LDB56
       LDA $C8
       BMI LDB56
       LDA $F6
       BPL LDB74
LDB21:
       LDA $87
       CMP $A1
       BCC LDB3B
       ADC #$FB
       CMP $A1
       BCS LDB3B
       LDA $CD
       CMP #$01
       BNE LDB3B
       LDA #$00
       STA $CD
       STA $CC
       BEQ LDB50
LDB3B:
       LDA $88
       CMP $A1
       BCC LDB59
       SBC #$0E
       CMP $A1
       BCS LDB59
       LDA $D6
       CMP #$06
       BCS LDB59
       JSR LDC43
LDB50:
       LDA $F6
       AND #$7F
       STA $F6
LDB56:
       JMP LDBA9
LDB59:
       LDX $A1
       DEX
       LDA $E4
       LSR
       LSR
       LSR
       TAY
       LDA $AC
       AND LDCE8,Y
       CMP #$01
       BNE LDB6C
       DEX
LDB6C:
       CPX #$1E
       BCC LDB50
       STX $A1
       BNE LDBA9
LDB74:
       LDA $94
       CMP #$FF
       BEQ LDBA9
       AND #$F8
       SEC
       SBC $D7
       BMI LDBA9
       STA $80
       LDA $AC
       AND #$3F
       BEQ LDB91
       CMP #$15
       BEQ LDB91
       CMP #$2A
       BNE LDBA9
LDB91:
       LDA $E4
       CLC
       ADC #$2D
       CMP $80
       BCS LDBA9
       LDA $80
       ADC #$FD
       STA $A1
       LDA $F6
       ORA #$80
       STA $F6
       JMP LDB21
LDBA9:
       JMP LDFF2
```

## Примечание

Для сборки `bank0.asm` этот блок **остаётся** как `.byte`.
Этот MD-файл — **документация для книги**, а не код для сборки.
