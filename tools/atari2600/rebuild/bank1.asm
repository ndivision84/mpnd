; Disassembly of /Users/abayrak/Downloads/mpng/work/2600/bank1.bin
; Disassembled Thu Dec 10 18:46:05 2026
; Using DiStella v3.02-SNAPSHOT
;
; СЕССИЯ 27: PLAYFIELD KERNEL
; СЕССИЯ 32: TITLE / GAME OVER / JOYSTICK
; Command Line: distella -paf /Users/abayrak/Downloads/mpng/work/2600/bank1.bin 
;

      processor 6502
VBLANK  =  $01
WSYNC   =  $02
NUSIZ0  =  $04
NUSIZ1  =  $05
COLUP0  =  $06
COLUP1  =  $07
COLUPF  =  $08
COLUBK  =  $09
CTRLPF  =  $0A
REFP0   =  $0B
REFP1   =  $0C
PF0     =  $0D
PF1     =  $0E
PF2     =  $0F
RESP0   =  $10
RESP1   =  $11
RESM0   =  $12
RESM1   =  $13
RESBL   =  $14
AUDC0   =  $15
AUDF0   =  $17
AUDV0   =  $19
GRP0    =  $1B
GRP1    =  $1C
ENAM0   =  $1D
ENAM1   =  $1E
ENABL   =  $1F
HMP0    =  $20
HMP1    =  $21
HMM0    =  $22
HMM1    =  $23
HMBL    =  $24
VDELP0  =  $25
VDELP1  =  $26
HMOVE   =  $2A
HMCLR   =  $2B
SWCHB   =  $0282
INTIM   =  $0284
TIM64T  =  $0296
LF002   =   $F002
LF007   =   $F007
LF508   =   $F508

       ORG $F000


; ============================================================================
; START — точка входа (hot-start)
; Вход:  Bank 1 активен (по умолчанию при power-on).
; Действие: STA $FFF8 — switch на Bank 0, затем код продолжается в Bank 0.
; Выход: Bank 0 активен, PC = $F003 (в Bank 0).
; ============================================================================

START:
       STA    LFFF8   
       .byte $04 ;.NOP
       .byte $07 ;.SLO
       ORA    $8508   
       .byte $02 ;.JAM
       STA    RESP1   
       LDY    #$00    
       STY    VBLANK  
       STY    NUSIZ0  
       STY    NUSIZ1  
       STY    COLUPF  
       LDA    #$30    
       CLC            
       NOP            
       STA    HMP1    
       STA    WSYNC   
       LDA    $9A     

; ============================================================================
; LF01F — начальная инициализация кадра (VBLANK)
; Вход:  A = значение из $9A, X/Y — неизвестны.
; Действие: обнуление VBLANK/NUSIZ/COLUPF, установка HMP1/WSYNC,
;           загрузка цвета из $FDE2, подготовка HMOVE.
; Выход: подготовлены регистры для отрисовки верхней части экрана.
; ============================================================================

LF01F: SBC    #$0F    
       BCS    LF01F   
       EOR    #$07    
       ASL            
       ASL            
       ASL            
       ASL            
       STA    HMBL    
       STA    RESBL   
       STA    WSYNC   
       STA    HMOVE   
       LDA    #$FF    
       ROR    $8F     
       ROL            
       STA    $81     
       LDA    $8F     
       AND    #$07    
       TAX            
       LDA    LFDE2,X 
       STA    COLUP0  
       LDA    $8F     
       LSR            
       LSR            
       LSR            
       LSR            
       AND    #$07    
       TAX            
       LDA    LFDE2,X 
       STA    COLUP1  
       STA    HMCLR   
       BIT    $AD     
       BVS    LF058   
       LDY    #$8F    
LF058: STY    HMBL    
       STA    WSYNC   
       STA    HMOVE   
       STY    ENABL   
       LDY    #$00    
       STY    COLUPF  
       STY    CTRLPF  
       LDA    $92     
       NOP            
       NOP            
       NOP            
       STA    $80     
       INY            
       LDA    #$FF    
       ROL            
       STA    $83     
       LDA    $CE     
       STA    $98     
       LDA    $D0     
       STA    $99     
       LDA    #$A0    
       STA    $92     
       LDA    $9B     
       JMP    LF0C6   

; ============================================================================
; LF084 — цикл отрисовки спрайтов игроков (верхняя часть экрана)
; Вход:  $80 — указатель на данные спрайта 0, $82 — спрайта 1.
; Действие: на каждом сканлайне — LDA ($80),Y → STA GRP0/GRP1,
;           установка COLUPF из LFD80,Y.
; Выход: $80/GRP0/GRP1 обновлены; Y++ (счётчик строк).
; ============================================================================

LF084: INY            
       LDX    #$00    
       STX    GRP0    
       CPY    #$32    
       BPL    LF093   
       LDA    $90     
       LDX    $94     
       BNE    LF097   
LF093: LDA    $91     
       LDX    $96     
LF097: STX    $80     
       LSR            
       STA    WSYNC   
       STA    HMOVE   
       AND    #$07    
       TAX            
       LDA    ($82),Y 
       STA    GRP1    
       LDA    LFD80,Y 
       STA    COLUPF  
       LDA    LFDE2,X 
       STA    $0106   
       INY            
       LDA    ($82),Y 
       TAX            
       INY            
       LDA    #$FF    
       ROL            
       STA    $81     
       CPY    #$32    
       BPL    LF0C3   
       LDA    $9D     
       JMP    LF0C6   

; ============================================================================
; LF0C3 — выбор следующего значения Y (продолжение отрисовки)
; Вход:  Y = текущая строка, $9D/$9F — альтернативные значения.
; Действие: CMP #$11 → SBC #$04 → ADC #$A5 (wrap-логика).
; Выход: A = скорректированное значение Y для HMOVE.
; ============================================================================

LF0C3: LDA    $9F     
       NOP            
LF0C6: CMP    #$11    
       BCS    LF0D2   
       SBC    #$04    
       BCS    LF0D4   
       ADC    #$A5    
       BNE    LF0D6   
LF0D2: NOP            
       NOP            
LF0D4: NOP            
       NOP            
LF0D6: SEC            
       STX    GRP1    
       STA    HMOVE   

; ============================================================================
; LF0DB — отрисовка с wrap-логикой (SBC #$0F)
; Вход:  A = скорректированное значение Y.
; Действие: SBC #$0F → EOR #$07 → ASL×4 → HMP0/RESP0.
; Выход: HMP0 и RESP0 установлены для позиционирования спрайта 0.
; ============================================================================

LF0DB: SBC    #$0F    
       BCS    LF0DB   
       EOR    #$07    
       ASL            
       ASL            
       ASL            
       ASL            
       STA    HMP0    
       STA    RESP0   
       STA    WSYNC   
       STA    HMOVE   
       LDA    ($80),Y 
       STA    GRP0    
       LDA    ($82),Y 
       STA    GRP1    
       CPY    #$08    
       BPL    LF10B   
       STY    HMP0    
       INY            
       LDX    $93     
       LDA    ($80),Y 
       STA    GRP0    
       LDA    #$A3    
       STA    $93     
       LDA    $9C     
       JMP    LF150   
LF10B: JMP    LF1B2   

; ============================================================================
; LF10E — второй блок отрисовки (средняя часть экрана)
; Вход:  Y = текущая строка, $90/$91 — альтернативные значения.
; Действие: LSR×5 → выбор COLUP0/COLUP1, обновление COLUPF.
; Выход: продолжение цикла отрисовки с новыми цветами.
; ============================================================================

LF10E: INY            
       CPY    #$32    
       BPL    LF118   
       LDA    $90     
       JMP    LF11A   
LF118: LDA    $91     
LF11A: LSR            
       LSR            
       LSR            
       LSR            
       LSR            
       TAX            
       LDA    ($80),Y 
       STA    GRP0    
       LDA    LFDE2,X 
       STA    WSYNC   
       STA    HMOVE   
       STA    COLUP1  
       LDA    #$00    
       LDX    LFD80,Y 
       INY            
       STA    GRP1    
       STX    COLUPF  
       LDA    ($80),Y 
       STA    GRP0    
       NOP            
       LDA    #$FF    
       ROL            
       STA    $83     
       CPY    #$3C    
       BPL    LF14B   
       LDA    $9E     
       LDX    $95     
       BNE    LF150   

; ============================================================================
; LF14B — третий блок (выбор Y из $97/$A0)
; Вход:  $9E/$A0 — альтернативные значения Y.
; Действие: CMP #$11 → SBC #$04 → ADC #$A5 (wrap).
; Выход: $82 обновлён (указатель спрайта 1).
; ============================================================================

LF14B: LDX    $97     
       LDA    $A0     
       NOP            
LF150: CMP    #$11    
       BCS    LF15C   
       SBC    #$04    
       BCS    LF15E   
       ADC    #$A5    
       BCS    LF160   
LF15C: NOP            
       NOP            
LF15E: NOP            
       NOP            
LF160: SEC            
       STX    $82     
       LDX    #$00    
       STX    GRP1    
       STA    WSYNC   
       STA    HMOVE   
LF16B: SBC    #$0F    
       BCS    LF16B   
       EOR    #$07    
       ASL            
       ASL            
       ASL            
       ASL            
       STA    HMP1    
       STA    RESP1   
       STA    WSYNC   
       STA    HMOVE   
       INY            
       LDA    ($80),Y 
       STA    GRP0    
       LDA    ($82),Y 
       STA    GRP1    
       LDA    #$00    
       STA    HMP1    
       CPY    #$0A    
       BPL    LF1B2   
       INY            
       LDA    ($80),Y 
       STA    GRP0    
       STA    WSYNC   
       STA    HMOVE   
       LDA    ($82),Y 
       STA    GRP1    
       LDA    LFD80,Y 
       STA    COLUPF  
LF1A0: INY            
       LDA    ($80),Y 
       STA    GRP0    
       LDA    ($82),Y 
       STA    WSYNC   
       STA    HMOVE   
       STA    GRP1    
       LDA    LFD80,Y 
       STA    COLUPF  

; ============================================================================
; LF1B2 — четвёртый блок (ракеты / ENAM1)
; Вход:  A = данные спрайта, Y = текущая строка.
; Действие: обнуление HMP0/ENAM1, ASL $99 (сдвиг), настройка COLUPF.
; Выход: подготовка к отрисовке ракет (RESM1/HMM1).
; ============================================================================

LF1B2: INY            
       LDA    ($80),Y 
       STA    GRP0    
       LDA    ($82),Y 
       LDX    $93     
       TXS            
       LDX    #$00    
       STX    HMP0    
       STX    ENAM1   
       LDX    LFD80,Y 
       INY            
       ASL    $99     
       BCS    LF1E6   
       STA    WSYNC   
       STA    HMOVE   
       STA    GRP1    
       STX    COLUPF  
       LDA    ($80),Y 
       STA    GRP0    
       STA    WSYNC   
       STA    HMOVE   
       LDA    ($82),Y 
       STA    GRP1    
       LDX    LFD80,Y 
       STX    COLUPF  
       JMP    LF217   
LF1E6: STA    WSYNC   
       STA    HMOVE   
       STA    $011C   
       STX    COLUPF  
       PLA            
LF1F0: SBC    #$0F    
       BCS    LF1F0   
       EOR    #$07    
       STA    RESM1   
       ASL            
       ASL            
       ASL            
       ASL            
       STA    HMM1    
       LDA    ($80),Y 
       STA    WSYNC   
       STA    HMOVE   
       STA    GRP0    
       LDA    ($82),Y 
       STA    GRP1    
       LDX    LFD80,Y 
       STX    COLUPF  
       LDA    #$02    
       STA    ENAM1   
       STA    HMM1    
       INC    $93     

; ============================================================================
; LF217 — пятый блок (мяч / ENAM0)
; Вход:  $92 — счётчик, Y = текущая строка.
; Действие: обнуление ENAM0, ASL $98 (сдвиг), настройка COLUPF.
; Выход: подготовка к отрисовке мяча (RESM0/HMM0).
; ============================================================================

LF217: INY            
       LDA    ($80),Y 
       STA    GRP0    
       LDA    ($82),Y 
       LDX    $92     
       TXS            
       LDX    #$00    
       STX    ENAM0   
       LDX    LFD80,Y 
       INY            
       ASL    $98     
       BCS    LF249   
       STA    WSYNC   
       STA    HMOVE   
       STA    GRP1    
       STX    COLUPF  
       STA    WSYNC   
       STA    HMOVE   
       LDA    ($80),Y 
       STA    GRP0    
       LDA    ($82),Y 
       STA    GRP1    
       LDX    LFD80,Y 
       STX    COLUPF  
       JMP    LF27A   
LF249: STA    WSYNC   
       STA    HMOVE   
       STA    $011C   
       STX    COLUPF  
       PLA            
LF253: SBC    #$0F    
       BCS    LF253   
       EOR    #$07    
       STA    RESM0   
       ASL            
       ASL            
       ASL            
       ASL            
       STA    HMM0    
       STA    WSYNC   
       STA    HMOVE   
       LDA    ($80),Y 
       STA    GRP0    
       LDA    ($82),Y 
       STA    GRP1    
       LDX    LFD80,Y 
       STX    COLUPF  
       LDA    #$02    
       STA    ENAM0   
       STA    HMM0    
       INC    $92     

; ============================================================================
; LF27A — шестой блок (проверка Y, переходы)
; Вход:  Y = текущая строка, $3A/$1E/$16/$32/$54/$4E — условия.
; Действие: CPY с константами → переходы на LF2A7/LF2AF/LF2B2/LF2B5/LF2C0.
; Выход: ветвление по текущей строке (управление отрисовкой).
; ============================================================================

LF27A: INY            
       LDA    ($80),Y 
       STA    GRP0    
       LDX    LFD80,Y 
       LDA    ($82),Y 
       STA    WSYNC   
       STA    HMOVE   
       STX    COLUPF  
       STA    GRP1    
       CPY    #$3A    
       BEQ    LF2A7   
       CPY    #$1E    
       BEQ    LF2AF   
       CPY    #$16    
       BEQ    LF2B2   
       CPY    #$32    
       BEQ    LF2B2   
       CPY    #$54    
       BEQ    LF2C0   
       CPY    #$4E    
       BEQ    LF2B5   
       JMP    LF1A0   

; ============================================================================
; LF2A7 — обновление таймеров ($98/$99) при достижении Y=3A
; Вход:  $CF/$D1 — новые значения таймеров.
; Действие: загрузка $98/$99, переход на LF10E.
; Выход: таймеры обновлены, продолжение отрисовки.
; ============================================================================

LF2A7: LDA    $CF     
       STA    $98     
       LDA    $D1     
       STA    $99     
LF2AF: JMP    LF10E   
LF2B2: JMP    LF084   

; ============================================================================
; LF2B5 — установка указателя $80 = $25, $81 = $FF (специальный случай)
; Вход:  нет (константы).
; Действие: LDA #$25 → STA $80; LDA #$FF → STA $81; JMP LF1A0.
; Выход: указатели спрайта обновлены.
; ============================================================================

LF2B5: LDA    #$25    
       STA    $80     
       LDA    #$FF    
       STA    $81     
       JMP    LF1A0   

; ============================================================================
; LF2C0 — переход к Playfield kernel (конец верхней части экрана)
; Вход:  $AD — проверка бита 6 (VBLANK).
; Действие: BVC LF2DE (если бит 6 = 0 → Playfield).
;           Иначе — ROL $AC, выбор COLUP0/COLUP1 из LFE0F,X.
; Выход: переход на Playfield (LF2DE) или установка цветов.
; ============================================================================

LF2C0: BIT    $AD     
       BVC    LF2DE   
       LDA    $AC     
       ROL            
       ROL            
       ROL            
       ROL            
       AND    #$07    
       TAX            
       LDA    LFE0F,X 
       STA    COLUP0  
       STA    COLUP1  
       LDX    #$0F    
LF2D6: STA    WSYNC   
       DEX            
       BPL    LF2D6   
       JMP    LF7E6   

; ============================================================================
; LF2DE — PLAYFIELD KERNEL (начало)
; Назначение: отрисовка ландшафта (дороги/холмов) через PF0/PF1/PF2.
; Вход:  $99/$98 — битовые счётчики, $93/$92 — индексы скроллинга.
; Действие: цикл из 3-х копий PF0/PF1/PF2 (PLA со стека), HMOVE на каждом.
; Выход: ландшафт отрисован, $92/$93 обновлены для следующего кадра.
; ============================================================================

LF2DE: LDY    #$00    
       STY    GRP1    
       LDA    #$FC    
       STA    COLUP0  
       LDX    #$AD    
       TXS            
       LDX    #$01    
       LDA    #$72    
       STA    COLUPF  
       STY    ENABL   
       STY    REFP0   
       STY    REFP1   

; ============================================================================
; LF2F5 — цикл отрисовки первой копии PF0/PF1/PF2
; Вход:  стек = данные ландшафта, $99 — счётчик.
; Действие: PLA → STA PF0/PF1/PF2, WSYNC + HMOVE на каждом сканлайне.
; Выход: первая треть ландшафта отрисована, $81 обновлён.
; ============================================================================

LF2F5: STA    WSYNC   
       STA    HMOVE   
       PLA            
       STA    PF0     
       PLA            
       STA    PF1     
       PLA            
       STA    PF2     
       STY    ENAM1   
       STY    $81     
       ASL    $99     
       BCS    LF310   
       STA    WSYNC   
       STA    HMOVE   
       BCC    LF32E   

; ============================================================================
; LF310 — обработка скроллинга левой части ландшафта
; Вход:  $93 — индекс скроллинга, ($80),Y — данные.
; Действие: INC $93 → LDA ($80),Y → wrap (SBC #$0F → EOR #$07 → ASL×4).
; Выход: HMM1/RESM1 настроены, ENAM1 активирован (ракета 1).
; ============================================================================

LF310: INC    $93     
       LDA    $93     
       STA    $80     
       LDA    ($80),Y 
       STA    WSYNC   
       STA    HMOVE   
LF31C: SBC    #$0F    
       BCS    LF31C   
       EOR    #$07    
       ASL            
       ASL            
       ASL            
       ASL            
       STA    HMM1    
       STA    RESM1   
       LDA    #$02    
       STA    ENAM1   

; ============================================================================
; LF32E — отрисовка второй копии PF0/PF1/PF2
; Вход:  стек = данные ландшафта, $98 — счётчик.
; Действие: PLA → STA PF0/PF1/PF2, HMCLR (сброс), ASL $98.
; Выход: вторая треть ландшафта отрисована, $92 обновлён.
; ============================================================================

LF32E: STA    WSYNC   
       STA    HMOVE   
       PLA            
       STA    PF0     
       PLA            
       STA    PF1     
       PLA            
       STA    PF2     
       STA    HMCLR   
       ASL    $98     
       STY    ENAM0   
       BCC    LF367   
       INC    $92     
       LDA    $92     
       STA    $80     
       LDA    ($80),Y 
       STA    WSYNC   
       STA    HMOVE   
LF34F: SBC    #$0F    
       BCS    LF34F   
       EOR    #$07    
       ASL            
       ASL            
       ASL            
       ASL            
       STA    HMM0    
       STA    RESM0   
       LDA    #$02    
       STA    ENAM0   
       STA    WSYNC   
       STA    HMOVE   
       BNE    LF36F   

; ============================================================================
; LF367 — обработка скроллинга правой части ландшафта
; Вход:  $92 — индекс скроллинга, ($80),Y — данные.
; Действие: INC $92 → LDA ($80),Y → wrap (SBC #$0F → EOR #$07 → ASL×4).
; Выход: HMM0/RESM0 настроены, ENAM0 активирован (ракета 0).
; ============================================================================

LF367: STA    WSYNC   
       STA    HMOVE   
       STA    WSYNC   
       STA    HMOVE   
LF36F: PLA            
       STA    PF0     
       PLA            
       STA    PF1     
       PLA            
       STA    PF2     
       STA    HMCLR   
       LDA    $87     
       AND    #$07    
       STA    NUSIZ0  
       LDA    $86     
       STA    $82     
       STA    WSYNC   
       STA    HMOVE   
       DEX            
       BNE    LF38E   
       JMP    LF2F5   

; ============================================================================
; LF38E — настройка цвета фона (COLUBK) и мяча (ENABL)
; Вход:  $CD (мяч), $CC (счётчик), $87 (NUSIZ0), $86 (NUSIZ1).
; Действие: LDA $CD → TAX → LDA LFE08,X → STA $96 (счётчик/сдвиг).
;           LDA $87 → ROL×3 → AND #$03 → ADC #$FE → STA $81.
; Выход: $96, $81, COLUBK, COLUPF настроены для нижней части.
; ============================================================================

LF38E: LDA    $CD     
       AND    #$07    
       TAX            
       LDA    LFE08,X 
       STA    $96     
       LDA    $87     
       ROL            
       ROL            
       ROL            
       AND    #$03    
       CLC            
       ADC    #$FE    
       STA    $81     
       LDA    $CC     
       STA    WSYNC   
       STA    HMOVE   
LF3AA: SBC    #$0F    
       BCS    LF3AA   
       EOR    #$07    
       ASL            
       ASL            
       ASL            
       ASL            
       STA    HMBL    
       STA    RESBL   
       LDA    #$72    
       STA    COLUBK  
       STA    WSYNC   
       STA    HMOVE   
       LDX    #$00    
       STX    PF0     
       STX    PF1     
       STX    PF2     
       LDA    #$FC    
       STA    COLUPF  
       TXA            
       ASL    $99     
       STA    HMCLR   
       STA    ENAM1   
       BCC    LF3DB   
       LDX    $93     
       TXS            
       PLA            
       LDX    #$02    

; ============================================================================
; LF3DB — отрисовка ракет (RESM0/RESM1) и цветов
; Вход:  $85 (указатель 1), $88 (ROL-значение), $92 (счётчик).
; Действие: LDA $85 → STA $80; LDA $88 → ROL×3 → AND #$03 → ADC #$FD → $83.
;           ASL $98 → BCC LF42D (пропуск INC $92).
; Выход: HMM0/RESM0/ENAM0 настроены, $92 обновлён.
; ============================================================================

LF3DB: STA    WSYNC   
       STA    HMOVE   
LF3DF: SBC    #$0F    
       BCS    LF3DF   
       EOR    #$07    
       ASL            
       ASL            
       ASL            
       ASL            
       STA    HMM1    
       STA    RESM1   
       STX    ENAM1   
       STA    WSYNC   
       STA    HMOVE   
       LDA    $85     
       STA    $80     
       LDA    $88     
       ROL            
       ROL            
       ROL            
       AND    #$03    
       CLC            
       ADC    #$FD    
       STA    $83     
       STA    HMCLR   
       STA    WSYNC   
       STA    HMOVE   
       LDA    #$00    
       STA    ENAM0   
       ASL    $98     
       LDX    $92     
       TXS            
       BCC    LF42D   
       INC    $92     
       PLA            
       STA    WSYNC   
       STA    HMOVE   

; ============================================================================
; LF41B — настройка HMM0/RESM0 для ракеты 0
; Вход:  A = значение для wrap (SBC #$0F).
; Действие: SBC #$0F → EOR #$07 → ASL×4 → HMM0/RESM0.
; Выход: LDX #$02 (ENAM0 = 2), переход на LF433.
; ============================================================================

LF41B: SBC    #$0F    
       BCS    LF41B   
       EOR    #$07    
       ASL            
       ASL            
       ASL            
       ASL            
       STA    HMM0    
       STA    RESM0   
       LDX    #$02    
       BNE    LF433   
LF42D: STA    WSYNC   
       STA    HMOVE   
       LDX    #$00    

; ============================================================================
; LF433 — настройка CTRLPF и цветов игроков
; Вход:  $88 (ROL-значение), $87 (NUSIZ0), $8E (COLUP0).
; Действие: LDA #$20 → STA CTRLPF; LDA $88 → LSR×3 → TAY → LDA LFE00,Y → TAX.
;           LDA $87 → LSR×3 → TAY → LDA LFEE8,Y → COLUP0.
; Выход: CTRLPF = SCORE, COLUP0 настроен, LDY #$01 (VDELP1).
; ============================================================================

LF433: STA    WSYNC   
       STA    HMOVE   
       STX    ENAM0   
       LDA    #$20    
       STA    CTRLPF  
       LDA    $88     
       LSR            
       LSR            
       LSR            
       AND    #$07    
       TAY            
       LDA    LFE00,Y 
       TAX            
       LDA    $87     
       LSR            
       LSR            
       LSR            
       AND    #$07    
       TAY            
       LDA    LFEE8,Y 
       STA    COLUP0  
       STA    HMCLR   
       LDA    $8E     
       STA    WSYNC   
       STA    HMOVE   

; ============================================================================
; LF45E — отрисовка GRP0/GRP1 с VDELP (вертикальная задержка)
; Вход:  $8B (wrap), $8E (COLUP0), $80 (указатель спрайта 0).
; Действие: SBC #$0F → EOR #$07 → ASL×4 → HMP0/RESP0.
;           STY VDELP1, DEY, STY GRP0, STY VDELP0.
; Выход: GRP0/GRP1 отрисованы с задержкой, HMP0/RESP0 настроены.
; ============================================================================

LF45E: SBC    #$0F    
       BCS    LF45E   
       EOR    #$07    
       ASL            
       ASL            
       ASL            
       ASL            
       STA    HMP0    
       STA    RESP0   
       STA    WSYNC   
       STA    HMOVE   
       LDY    #$01    
       STY    VDELP1  
       DEY            
       STY    GRP0    
       STY    VDELP0  
       LDA    $8B     
       CMP    #$11    
       BCS    LF485   
       SBC    #$04    
       BCS    LF485   
       ADC    #$A5    
LF485: SEC            
       STA    HMCLR   
       STA    WSYNC   
       STA    HMOVE   
       STY    ENAM1   
       STX    COLUP1  
       STA    WSYNC   
       STA    HMOVE   

; ============================================================================
; LF494 — настройка HMP1/RESP1 для спрайта 1
; Вход:  A = значение для wrap (SBC #$0F).
; Действие: SBC #$0F → EOR #$07 → ASL×4 → HMP1/RESP1.
;           LDY #$0C → LDA ($80),Y → STA GRP0.
; Выход: HMP1/RESP1 настроены, GRP0 отрисован.
; ============================================================================

LF494: SBC    #$0F    
       BCS    LF494   
       EOR    #$07    
       ASL            
       ASL            
       ASL            
       ASL            
       STA    HMP1    
       STA    RESP1   
       STA    WSYNC   
       STA    HMOVE   
       LDY    #$0C    
       LDA    ($80),Y 
       STA    GRP0    
       LDX    $92     
       TXS            
       INY            
       LDA    ($80),Y 
       INY            
       TAX            
       STA    HMCLR   
       ASL    $98     
       LDA    #$00    
       STA    ENAM0   
       BCC    LF4D9   
       INC    $93     
       PLA            
       STA    WSYNC   
       STA    HMOVE   
       STX    GRP0    

; ============================================================================
; LF4C7 — настройка RESM0/HMM0 для ракеты 0 (финал Playfield)
; Вход:  A = значение для wrap (SBC #$0F).
; Действие: SBC #$0F → EOR #$07 → ASL×4 → RESM0/HMM0.
;           LDX #$02 (ENAM0 = 2), переход на LF4E1.
; Выход: RESM0/HMM0 настроены, ENAM0 активирован.
; ============================================================================

LF4C7: SBC    #$0F    
       BCS    LF4C7   
       EOR    #$07    
       ASL            
       ASL            
       ASL            
       ASL            
       STA    RESM0   
       STA    HMM0    
       LDX    #$02    
       BNE    LF4E1   
LF4D9: STA    WSYNC   
       STA    HMOVE   
       STX    GRP0    
       LDX    #$00    
LF4E1: STA    WSYNC   
       STA    HMOVE   
       LDA    #$00    
       STA    ENABL   
       LDA    ($80),Y 
       STA    GRP0    
       LDA    $88     
       AND    #$07    
       STA    NUSIZ1  
       INY            
       LDA    ($80),Y 
       STA    HMCLR   
       STA    WSYNC   
       STA    HMOVE   
       STA    GRP0    
       STX    ENAM0   
       LDA    $96     
       STA    ENABL   
       LSR    $96     
       INY            
       CPY    #$16    
       BNE    LF4E1   
       LDA    ($80),Y 
       INY            
       TAX            
       LDA    $84     
       ROR            
       ROR            
       ROR            
       ORA    $F5     
       AND    #$80    
       STA    ENABL   
       BPL    LF53D   
       PLA            
       SEC            
       STA    WSYNC   
       STA    HMOVE   
       STX    GRP0    
LF524: SBC    #$0F    
       BCS    LF524   
       EOR    #$07    
       ASL            
       ASL            
       ASL            
       ASL            
       STA    RESM0   
       STA    HMM0    
       LDA    $84     
       STA    WSYNC   
       STA    HMOVE   
       EOR    #$02    
       TAX            
       BNE    LF549   
LF53D: STA    WSYNC   
       STA    HMOVE   
       STX    GRP0    
       LDX    #$00    
       STA    WSYNC   
       STA    HMOVE   
LF549: STX    ENAM0   
       LDA    ($82),Y 
       STA    GRP1    
       LDA    ($80),Y 
       STA    GRP0    
       LDA    $96     
       STA    ENABL   
       LSR    $96     
       STA    HMCLR   
       LDA    $84     
       AND    #$02    
       BEQ    LF569   
       LDA    $87     
       AND    #$07    
       ORA    #$20    
       STA    NUSIZ0  
LF569: STA    WSYNC   
       STA    HMOVE   
       INY            
       LDA    ($82),Y 
       STA    GRP1    
       LDA    ($80),Y 
       STA    GRP0    
       LDA    #$00    
       STA    ENABL   
       INY            
       LDA    ($82),Y 
       STA    GRP1    
       TXA            
       EOR    $84     
       STA    WSYNC   
       STA    HMOVE   
       TAX            
       STA    ENAM0   
       LDA    ($80),Y 
       STA    GRP0    
       LDA    $96     
       STA    ENABL   
       TXA            
       EOR    $84     
       INY            
       STA    WSYNC   
       STA    HMOVE   
       STA    ENAM0   
       LDA    ($82),Y 
       STA    GRP1    
       LDA    ($80),Y 
       STA    GRP0    
       LDX    #$00    
       STX    ENABL   
       INY            
       LDA    ($82),Y 
       STA    GRP1    
       LDA    ($80),Y 
       TAX            
       INY            
       LDA    $8D     
       CMP    #$11    
       BCS    LF5BC   
       SBC    #$04    
       BCS    LF5BC   
       ADC    #$A5    
LF5BC: STA    $95     
       SEC            
       STA    WSYNC   
       STA    HMOVE   
       STX    GRP0    
LF5C5: SBC    #$0F    
       BCS    LF5C5   
       EOR    #$07    
       ASL            
       ASL            
       ASL            
       ASL            
       STA    RESM1   
       STA    WSYNC   
       STA    HMOVE   
       STA    $84     
       LDA    ($82),Y 
       STA    GRP1    
       LDA    ($80),Y 
       STA    GRP0    
       INY            
       LDA    ($82),Y 
       STA    GRP1    
       LDA    ($80),Y 
       TAX            
       LDA    #$00    
       STA    ENAM0   
       LDA    $8C     
       CMP    #$11    
       BCS    LF5F7   
       SBC    #$04    
       BCS    LF5F7   
       ADC    #$A5    
LF5F7: STA    $94     
       SEC            
       STA    WSYNC   
       STA    HMOVE   
       STX    GRP0    
LF600: SBC    #$0F    
       BCS    LF600   
       EOR    #$07    
       ASL            
       ASL            
       ASL            
       ASL            
       STA    RESM0   
       STA    WSYNC   
       STA    HMOVE   
       TAX            
       INY            
       LDA    ($82),Y 
       STA    GRP1    
       LDA    ($80),Y 
       STA    GRP0    
       LDA    #$00    
       STA    GRP1    
       LDA    $84     
       STA    HMM1    
       STX    HMM0    
       NOP            
       LDA    $8A     
       AND    #$18    
       LSR            
       LSR            
       LSR            
       TAX            
       LDA    LFE04,X 
       STA    $90     
       LDY    $89     
       LDX    $8A     
       LDA    #$72    
       STA    COLUP0  
       STY    NUSIZ0  
       STA    COLUP1  
       STA    HMOVE   
       STX    NUSIZ1  
       LDA    #$D6    
       STA    COLUBK  
       STA    ENAM0   
       STA    ENAM1   
       LDX    #$00    
       STX    GRP0    
       LDA    $89     
       AND    #$18    
       LSR            
       LSR            
       LSR            
       TAX            
       LDA    LFE04,X 
       TAX            
       STA    HMCLR   
       LDY    $90     
       CLC            
       LDA    $94     
       STA    WSYNC   
       STA    HMOVE   
       STY    COLUP1  
       STX    COLUP0  
LF669: SBC    #$0F    
       BCS    LF669   
       EOR    #$87    
       ASL            
       STA    $83     
       STA    RESP0   
       STA    WSYNC   
       STA    HMOVE   
       LDA    $95     
LF67A: SBC    #$0F    
       BCS    LF67A   
       EOR    #$07    
       ASL            
       ASL            
       STA    $0184   
       STA    RESP1   
       STA    WSYNC   
       STA    HMOVE   
       LDY    #$D6    
       LDA    $89     
       AND    #$10    
       BNE    LF695   
       STY    COLUP0  
LF695: LDA    $8A     
       AND    #$10    
       BNE    LF69D   
       STY    COLUP1  
LF69D: LDA    $83     
       ASL            
       ASL            
       ASL            
       STA    HMP0    
       LDA    $84     
       ASL            
       ASL            
       STA    HMP1    
       LDA    $EC     
       AND    #$07    
       TAX            
       LDA    LFC5B,X 
       STA    $88     
       LDY    #$05    
       LDA    LFDE6,Y 
       STA    WSYNC   
       STA    HMOVE   
       DEY            
       LDX    #$00    
       STX    ENAM0   
       STX    ENAM1   
       STA    GRP1    
       STA    GRP0    
       LDA    $ED     
       LSR            
       LSR            
       LSR            
       LSR            
       TAX            
       LDA    LFC5B,X 
       STA    $86     
       STA    HMCLR   
       LDA    $ED     
       AND    #$0F    
       TAX            
       LDA    LFC5B,X 
       STA    $84     
       LDA    #$FC    
       STA    $85     
       STA    $87     
       STA    $89     
LF6E8: STA    WSYNC   
       STA    HMOVE   
       LDA    LFDE6,Y 
       STA    GRP1    
       STA    GRP0    
       LDA    ($86),Y 
       ASL            
       ASL            
       ASL            
       ASL            
       ORA    ($84),Y 
       STA.wy $0090,Y 
       LDA    ($88),Y 
       ASL            
       ASL            
       STA.wy $0095,Y 
       DEY            
       BPL    LF6E8   
       STA    WSYNC   
       STA    HMOVE   
       LDX    #$00    
       STX    GRP1    
       STX    GRP0    
       STX    NUSIZ0  
       STX    NUSIZ1  
       LDA    $EF     
       AND    #$03    
       CMP    #$02    
       BNE    LF722   
       LDX    #$00    
       BEQ    LF724   
LF722: LDX    #$D6    
LF724: STX    COLUP0  
       LDA    #$A5    
       SEC            
       SBC    $D7     
       CMP    #$A0    
       BCC    LF731   
       LDA    #$00    
LF731: CMP    #$11    
       BCS    LF73B   
       SBC    #$04    
       BCS    LF73B   
       ADC    #$A5    
LF73B: SEC            
       STA    WSYNC   
       STA    HMOVE   
LF740: SBC    #$0F    
       BCS    LF740   
       EOR    #$07    
       ASL            
       ASL            
       ASL            
       ASL            
       STA    HMP0    
       STA    RESP0   
       STA    WSYNC   
       STA    HMOVE   
       LDA    #$28    
       STA    GRP0    
       LDY    #$4F    
       SEC            
       LDA    $EA     
       AND    #$F0    
       BNE    LF763   
       STY    $8E     
       BEQ    LF766   
LF763: LSR            
       STA    $8E     
LF766: STA    HMCLR   
       LDA    $EA     
       AND    #$0F    
       BCC    LF774   
       BNE    LF774   
       STY    $8C     
       BEQ    LF779   
LF774: ASL            
       ASL            
       ASL            
       STA    $8C     
LF779: LDA    $EB     
       AND    #$F0    
       BCC    LF785   
       BNE    LF785   
       STY    $8A     
       BEQ    LF788   
LF785: LSR            
       STA    $8A     
LF788: LDA    #$10    
       LDX    #$0A    
       STA    WSYNC   
       STA    HMOVE   
       STA    GRP0    
       LDA    #$FC    
LF794: STA    $85,X   
       DEX            
       DEX            
       BPL    LF794   
       STA    WSYNC   
       STA    HMOVE   
       LDA    #$28    
       STA    GRP0    
       LDA    $EB     
       AND    #$0F    
       BCC    LF7AE   
       BNE    LF7AE   
       STY    $88     
       BEQ    LF7B3   
LF7AE: ASL            
       ASL            
       ASL            
       STA    $88     
LF7B3: STA    WSYNC   
       STA    HMOVE   
       LDX    #$00    
       STX    GRP0    
       LDA    $EC     
       AND    #$F0    
       BCC    LF7C7   
       BNE    LF7C7   
       STY    $86     
       BEQ    LF7CA   
LF7C7: LSR            
       STA    $86     
LF7CA: LDA    #$07    
       STA    $80     
       LDX    #$0C    
       BIT    $EE     
       BVS    LF7D6   
       LDX    #$F8    
LF7D6: STX    COLUP0  
       STX    COLUP1  
       LDA    #$00    
       STA    $84     
       BIT    $F9     
       BPL    LF7E6   
       LDA    #$AF    
       STA    $8E     
; ============================================================================
; LF7E6 — TITLE SCREEN (отрисовка стартового экрана)
; Назначение: рисует "MOON PATROL" и заставку.
; Вход:  $AD (Game State, бит 6 = 0 → Title Screen).
; Действие: LDX #$05, LDY #$0C → цикл: LDA LFB58,X → STA $84,Y
;           (копирование шрифта M-O-O-N в буфер отрисовки).
;           JSR LFD4D (Core Kernel) → LDA #$AA → STA $82.
; Выход: Шрифт "MOON" отрисован, переход к ожиданию нажатия кнопки.
; ============================================================================
LF7E6: STA    WSYNC   
       STA    HMOVE   
       LDY    #$00    
       STY    GRP0    
       STY    GRP1    
       INY            
       STA    WSYNC   
       STY    REFP0   
       STY    REFP1   
       STY    VDELP0  
       STY    VDELP1  
       DEY            
       LDA    #$10    
       STA    HMP1    
       STY    COLUBK  
       LDA    #$03    
       STA    NUSIZ0  
       STA    NUSIZ1  
       LDX    #$83    
       TXS            
       LDX    #$78    
       STA    RESP0   
       STA    RESP1   
       STA    WSYNC   
       STA    HMOVE   
       BIT    $AD     
       BVC    LF859   
       LDX    #$05    
       LDY    #$0C    
LF81D: DEY            
       LDA    #$FB    
       STA.wy $0084,Y 
       LDA    LFB58,X 
       DEY            
       STA.wy $0084,Y 
       DEX            
       BPL    LF81D   
       LDA    #$13    
       STA    $80     
       JSR    LFD4D   
       LDA    #$AA    
       STA    $82     
       LDA    #$FC    
       STA    $83     
       LDX    #$17    
LF83E: STA    WSYNC   
       DEX            
       BNE    LF83E   
       LDX    #$0A    
LF845: STA    WSYNC   
       CLC            
       LDA    $84,X   
       SBC    #$06    
       STA    $84,X   
       DEX            
       DEX            
       BPL    LF845   
       LDA    #$06    
       STA    $80     
       JMP    LF92D   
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
LF859: JSR    LFD4D   
       LDA    #$04    
       STA    $80     
       BIT    $AD     
       BPL    LF892   
       LDY    #$BF    
       LDA    #$4F    
       STA    $8E     
       STA    $8A     
       STA    $88     
       STA    $86     
       LDA    $F9     
       AND    #$20    
       BEQ    LF878   
       LDY    #$C4    
LF878: STY    $8C     
       LDA    #$87    
       BIT    $F9     
       BMI    LF886   
       LDA    #$BA    
       BVC    LF886   
       LDA    #$B7    
LF886: STA    $84     
LF888: STA    WSYNC   
       INX            
       CPX    #$09    
       BNE    LF888   
       JMP    LF92D   
LF892: LDA    #$A0    
       STA    $8A     
       LDA    #$A5    
       STA    $88     
       LDA    $EE     
       AND    #$0F    
       TAX            
       LDA    LFC5B,X 
       STA    $86     
       LDY    #$00    
       STY    $85     
       STY    $8D     
       LDA    #$90    
       STA    $84     
       LDA    #$95    
       STA    $8C     
       LDA    #$AA    
       STA    $8E     
       JSR    LFD4D   
       LDA    #$04    
       STA    $80     
       LDY    #$4F    
       BIT    $F8     
       BMI    LF901   
       BVS    LF901   
       LDA    $EF     
       LSR            
       LSR            
       AND    #$1F    
       SEC            
       LDY    #$0C    
       LDX    #$E2    
LF8D0: SBC    #$05    
       STX    $84,Y   
       DEY            
       DEY            
       BCS    LF8D0   
       ADC    #$05    
       TAX            
       LDA    LFCC9,X 
       STA.wy $0084,Y 
       LDA    #$CE    
LF8E3: DEY            
       DEY            
       BMI    LF8EC   
       STA.wy $0084,Y 
       BNE    LF8E3   
LF8EC: LDA    #$FC    
       STA    $85     
       STA    $8D     
       LDX    #$E7    
       LDA    $EF     
       CMP    #$68    
       BMI    LF8FC   
       LDX    #$EA    
LF8FC: STX    $84     
       JMP    LF92D   
LF901: STY    $86     
       STY    $84     
       BPL    LF909   
       LDY    #$8C    
LF909: STY    $8E     
       LDA    #$91    
       STA    $8C     
       LDA    #$96    
       STA    $8A     
       LDA    #$9B    
       STA    $88     
       STA    WSYNC   
       STA    WSYNC   
       LDX    #$FC    
       STX    $85     
       STX    $87     
       STX    $89     
       STX    $8B     
       STX    $8D     
       STX    $8F     
       LDY    #$4F    
       STY    $84     

; ============================================================================
; LF92D — ГЛАВНАЯ ЛОГИКА КАДРА (Physics & Timers)
; Назначение: обновление таймеров, анимации, выбор врага, проверка коллизий.
; Вход:  $AD (Game State), $AC (счётчик кадров), $E5 (анимация).
; Действие: JSR LFD4D (Core Kernel) → STX VDELP1 → TIM64T = $31.
;           LDA $AD → BMI (выход если Game Over) → LDA $AC → AND #$07.
; Выход: таймеры обновлены, анимация $E5 циклически меняется (0-$BF).
; ============================================================================

LF92D: JSR    LFD4D   
       STX    VDELP1  
       LDA    #$31    
       STA    TIM64T  
       LDA    $AD     
       BMI    LF9A4   
       LDA    $AC     
       AND    #$07    
       BNE    LF9A4   
       LDX    $E5     
       INX            
       CPX    #$C0    
       BNE    LF94A   
       LDX    #$00    

; ============================================================================
; LF94A — сохранение счётчика анимации ($E5)
; Вход:  X = новое значение анимации (после INX).
; Действие: CPX #$C0 → BNE → LDX #$00 (сброс, если >= $C0).
; Выход: $E5 обновлён, цикл анимации продолжается.
; ============================================================================

LF94A: STX    $E5     
       LDY    $E8     
       BEQ    LF976   
       LDA    $E9     
       INC    $E9     
       CMP    LFB3D,Y 
       BCC    LF961   
LF959: LDA    #$00    
       STA    $E9     
       STA    $E8     
       BEQ    LF972   
LF961: ADC    LFB41,Y 
       TAX            
       LDA    LFCEF,X 
       STA    AUDF0   
       LDA    LF002,Y 
       STA    AUDC0   
       LDA    LFB28,X 
LF972: STA    AUDV0   
       BPL    LF9A4   

; ============================================================================
; LF976 — ВВОД ИГРОКА (Input) и обработка SWCHB
; Вход:  $F8 (кнопка Fire), SWCHB (переключатели консоли).
; Действие: LDA $F8 → AND #$F0 → BNE (если нажата Fire → выход).
;           BIT SWCHB → BVC LF959 (если Select не нажат → сброс врага).
;           Иначе — TXA → AND #$0F → STA $80 (индекс таблицы).
; Выход: $80 обновлён (для LFD23/LFC4F), AUDC0 настроен.
; ============================================================================

LF976: LDA    $F8     
       AND    #$F0    
       BNE    LF9A4   
       BIT    SWCHB   
       BVC    LF959   
       TXA            
       AND    #$0F    
       STA    $80     
       TXA            
       LSR            
       LSR            
       LSR            
       LSR            
       TAX            
       LDA    LFD23,X 
       CLC            
       ADC    $80     
       TAY            
       LDA    LFCFF,Y 
       STA    AUDC0   
       LDA    LFC4F,X 
       ADC    $80     
       TAY            
       LDA    LFD2F,Y 
       TAY            
       BPL    LF9A6   
; ============================================================================
; LF9A4 — GAME OVER EXIT (выход при Game Over)
; Назначение: обработка окончания игры (все жизни потеряны).
; Вход:  $AD (Game State, бит 7 = 1 → Game Over).
; Действие: LDA #$80 → JMP LFFF2 (switch на Bank 0).
; Выход: управление передаётся в Bank 0 для отображения Game Over.
; ============================================================================
LF9A4: LDA    #$80    
LF9A6: JMP    LFFF2   

; ============================================================================
; LF9A9 — ОБРАБОТКА ПОЗИЦИЙ ПУЛЬ (Bullet positions)
; Вход:  $97 (флаг), $94/$95 (X/Y после wrap), $D5 (таймер пули).
; Действие: LDA $97 → LSR×2 → BCS (если бит 1 → LF9C9).
;           LDA $94 → CMP #$FF → BEQ (если X = $FF → LF9C3).
;           LDX #$00 → BEQ LF9DF (сброс пули).
; Выход: $8B, $88, $86 (данные для отрисовки пули).
; ============================================================================

LF9A9: LDA    $97     
       LSR            
       LSR            
       BCS    LF9C9   
       AND    #$04    
       BNE    LF9BD   
       LDA    $94     
       CMP    #$FF    
       BEQ    LF9C3   
       LDX    #$00    
       BEQ    LF9DF   
LF9BD: LDA    $94     
       CMP    #$FF    
       BNE    LF9DD   
LF9C3: LDX    #$04    
       LDA    #$00    
       BEQ    LF9D9   
LF9C9: AND    #$01    
       BEQ    LF9D3   
       LDA    $AC     
       LSR            
       LSR            
       AND    #$01    
LF9D3: CLC            
       ADC    #$02    
       TAX            
       LDA    $D5     
LF9D9: LDY    #$00    
       BEQ    LF9E5   
LF9DD: LDX    #$01    
LF9DF: TAY            
       AND    #$F8    
       SEC            
       SBC    $D7     
LF9E5: STA    $8B     
       TYA            
       AND    #$07    
       STA    $88     
       LDA    LFF15,X 
       STA    $86     
       LDA    LFF1A,X 
       ORA    $88     
       STA    $88     
       LDX    #$01    
       LDA    $D8     
       BEQ    LFA04   
       STA    $8D     
       LDA    #$30    
       BNE    LFA3B   

; ============================================================================
; LFA04 — ОБНОВЛЕНИЕ Y-ПОЗИЦИЙ ОБЪЕКТОВ (вертикальное движение)
; Вход:  X = индекс объекта (0 или 1), $94/X (Y-координата).
; Действие: TXA → TAY → INY → LDA $94,Y (Y-координата) → TAY.
;           CPY #$FF → BEQ LFA36 (если Y = $FF → пропуск).
;           AND #$07 → STA $80; TYA → AND #$F8 → SBC $D7 → STA $8C,X.
; Выход: $8C/X (X-координата), $89/X (Y-координата) обновлены.
; ============================================================================

LFA04: TXA            
       TAY            
       INY            
       LDA.wy $0094,Y 
       TAY            
       CPY    #$FF    
       BEQ    LFA36   
       AND    #$07    
       STA    $80     
       TYA            
       AND    #$F8    
       SEC            
       SBC    $D7     
       STA    $8C,X   
       LDA    $97     
       AND    #$08    
       BNE    LFA27   
       LDA    $80     
       ORA    #$30    
       BNE    LFA3B   
LFA27: LDA    $AC     
       LSR            
       LSR            
       AND    #$08    
       EOR    LFE5B,X 
       ORA    #$20    
       ORA    $80     
       BNE    LFA3B   
LFA36: INY            
       STY    $8C,X   
       LDA    #$38    
LFA3B: STA    $89,X   
       DEX            
       BPL    LFA04   
       INX            
       STX    $8F     
       STX    $90     
       STX    $91     
       LDA    $F6     
       BPL    LFA4C   
       DEX            

; ============================================================================
; LFA4C — настройка цветов и анимации для пуль
; Вход:  $F6 (флаг), $AC (счётчик кадров), $FA/X (буфер счёта).
; Действие: STX $84 (флаг); LDA $AC → LSR → AND #$0F → TAY.
;           LDA LFFE1,Y → STA $80 (индекс для пуль).
;           LDX #$05 → цикл по 6 байтам буфера $FA.
; Выход: $80 обновлён, $FA/X (6 байт) обработаны.
; ============================================================================

LFA4C: STX    $84     
       LDA    $AC     
       LSR            
       AND    #$0F    
       TAY            
       LDA    LFFE1,Y 
       STA    $80     
       LDX    #$05    

; ============================================================================
; LFA5B — ЦИКЛ ОБНОВЛЕНИЯ БУФЕРА СЧЁТА ($FA-$FF)
; Вход:  X = 5..0 (индекс буфера), $FA/X (байт счёта).
; Действие: LDA $FA,X → TAY → AND #$20 → BEQ (если бит 5 = 0 → LFA6D).
;           TYA → AND #$18 → LSR×3 → ADC #$06 → TAY → BNE LFA86.
; Выход: $92/X (Y-координата), $81 (COLUP0) обновлены.
; ============================================================================

LFA5B: LDA    $FA,X   
       TAY            
       AND    #$20    
       BEQ    LFA6D   
       TYA            
       AND    #$18    
       LSR            
       LSR            
       LSR            
       ADC    #$06    
       TAY            
       BNE    LFA86   
LFA6D: TYA            
       AND    #$03    
       CMP    #$03    
       BNE    LFA7F   
       STA    $9B,X   
       LDA    LFF0F,X 
       STA    $C2,X   
       LDY    #$06    
       BPL    LFA86   
LFA7F: BIT    $80     
       BPL    LFA85   
       ADC    #$03    
LFA85: TAY            
LFA86: LDA    LFDEC,Y 
       SEC            
       SBC    $C2,X   
       STA    $92,X   
       LDA    LFDF6,Y 
       STA    $81     
       TXA            
       LSR            
       AND    #$03    
       TAY            
       LDA    $81     
       BCC    LFAA0   
       ASL            
       ASL            
       ASL            
       ASL            

; ============================================================================
; LFAA0 — настройка REFP0/REFP1 (отражение спрайтов)
; Вход:  $80 (AND #$0F), $AC (счётчик кадров).
; Действие: LDA $80 → AND #$0F → STA REFP0/REFP1.
;           LDA $AC → LSR → BCS (если бит 0 → LFAE5).
;           LDA $D3 → BEQ LFAE5.
; Выход: REFP0/REFP1 настроены, $AD обновлён (Game State).
; ============================================================================

LFAA0: ORA.wy $008F,Y 
       STA.wy $008F,Y 
       DEX            
       BPL    LFA5B   
       LDA    $80     
       AND    #$0F    
       STA    REFP0   
       STA    REFP1   
       LDA    $AC     
       LSR            
       BCS    LFAE5   
       LDA    $D3     
       BEQ    LFAE5   
       STA    $8E     
       LDA    $AD     
       TAY            
       AND    #$FC    
       STA    $AD     
       TYA            
       AND    #$03    
       TAY            
       ADC    #$07    
       TAX            
       LDA    #$E9    
       STA    $80     
       LDA    $AC     
       AND    #$02    
       BNE    LFADD   
       INY            
       CPY    #$03    
       BNE    LFADD   
       LDY    #$00    
       STY    $D3     
LFADD: TYA            
       ORA    $AD     
       STA    $AD     
       JMP    LFB13   

; ============================================================================
; LFAE5 — ОБНОВЛЕНИЕ СОСТОЯНИЯ ИГРЫ (Game State)
; Вход:  $D6 (таймер), $E4 (сегмент), $AC (счётчик кадров).
; Действие: LDA $D6 → TAY → SBC #$15 → STA $80.
;           LDA $E4 → BPL (если E4 >= 0 → LFAFD) → ROL×4 → AND #$03 → ADC #$03.
; Выход: X (индекс таблицы), $8E (COLUP0) обновлены.
; ============================================================================

LFAE5: LDA    $D6     
       TAY            
       SEC            
       SBC    #$15    
       STA    $80     
       LDA    $E4     
       BPL    LFAFD   
       ROL            
       ROL            
       ROL            
       ROL            
       AND    #$03    
       CLC            
       ADC    #$03    
       TAX            
       BPL    LFB0A   
LFAFD: LDX    #$01    
       TYA            
       BNE    LFB0A   
       LDA    $AC     
       AND    #$0F    
       TAY            
       LDX    LFF01,Y 
LFB0A: LDA    $E4     
       AND    #$1F    
       CLC            
       ADC    #$1E    
       STA    $8E     

; ============================================================================
; LFB13 — НАСТРОЙКА УКАЗАТЕЛЕЙ ДЛЯ ОТРИСОВКИ (финал логики)
; Вход:  X (индекс из LFAE5), $80 (таймер), $E4 (сегмент).
; Действие: LDA LFEED,X → ADC $80 → STA $85 (указатель 1).
;           LDA LFEF7,X → STA $87 (указатель 2).
;           LDA INTIM → BNE (ожидание таймера) → JMP LF007 (переход в Bank 0).
; Выход: $85/$87 настроены, переход в Bank 0 для завершения кадра.
; ============================================================================

LFB13: LDA    LFEED,X 
       CLC            
       ADC    $80     
       STA    $85     
       LDA    LFEF7,X 
       STA    $87     
LFB20: LDA    INTIM   
       BNE    LFB20   
       JMP    LF007   

; ============================================================================
; LFB28 — ТАБЛИЦА ГРОМКОСТИ ЗВУКА (AUDV0) для разных событий
; Размер: 16 байт (0x00-0x0F) + 5 байт (0x10-0x14)
; Значения: 00 = тишина, 06 = средняя громкость, 0B = высокая.
; ============================================================================

LFB28: .byte $00,$06,$00,$06,$00,$00,$06,$06,$06,$06,$06,$06,$06,$06,$06,$06
       .byte $0B,$0A,$09,$07,$05

; ============================================================================
; LFB3D — ТАБЛИЦА СКОРОСТЕЙ/ТАЙМЕРОВ ВРАГОВ
; Размер: 4 байта (0x04, 0x04, 0x04, 0x0C)
; Значения: 04 = быстрый враг, 0C = медленный (Серый НЛО).
; ============================================================================

LFB3D: .byte $04,$04,$04,$0C

; ============================================================================
; LFB41 — ТАБЛИЦА X-СМЕЩЕНИЙ ВРАГОВ
; Размер: 23 байта
; Значения: 06, 00, 00, 04, 10, C6, ... (смещения для каждого типа).
; ============================================================================

LFB41: .byte $06,$00,$00,$04,$10,$C6,$60,$70,$38,$00,$FE,$7E,$16,$04,$05,$06
       .byte $07,$16,$17,$16,$17,$16,$17

; ============================================================================
; LFB58 — БЛОК СПРАЙТОВ (UFO, Танк, Машина, Мина, Ракета, Кратер, Цифры)
; Размер: ~250 байт (до LFC4E)
; Содержит: 4 кадра UFO, 2 кадра Танка, 2 кадра Машины, Мину, Ракету,
;           Кратер, Цифры счёта.
; ============================================================================

LFB58: .byte $EC,$D1,$B6,$9B,$80,$65,$3C,$42,$5A,$52,$5A,$42,$3C,$66,$66,$66
       .byte $66,$66,$66,$66,$66,$66,$66,$66,$66,$66,$66,$66,$6F,$7F,$39,$39
       .byte $10,$00,$EE,$42,$4E,$CA,$4E,$00,$60,$61,$63,$63,$67,$7F,$77,$77
       .byte $71,$75,$75,$71,$7F,$66,$66,$67,$E3,$C3,$C1,$80,$00,$EE,$A2,$EE
       .byte $A2,$EE,$00,$F0,$F8,$FC,$9C,$0E,$FF,$5B,$5B,$1B,$5B,$5B,$B1,$FF
       .byte $06,$06,$0E,$9C,$FC,$F8,$F0,$00,$0A,$0A,$0E,$0A,$04,$00,$0F,$1F
       .byte $3F,$39,$70,$FF,$59,$56,$36,$56,$56,$39,$FF,$60,$60,$70,$39,$3F
       .byte $1F,$0F,$00,$4A,$4A,$4E,$4A,$E4,$00,$06,$86,$C6,$C6,$E6,$FE,$8E
       .byte $BE,$BE,$BE,$BE,$BE,$FE,$66,$67,$E7,$C7,$C7,$86,$06,$00,$A8,$A8
       .byte $C8,$A8,$C8,$00,$06,$06,$06,$06,$0E,$0E,$1E,$1E,$36,$36,$66,$66
       .byte $C6,$C6,$86,$86,$06,$06,$06,$06,$38,$6C,$C6,$C6,$C6,$6C,$38,$00
       .byte $7E,$18,$18,$18,$18,$38,$38,$00,$FE,$C0,$E0,$3C,$06,$C6,$7C,$00
       .byte $FC,$06,$06,$7C,$06,$06,$FC,$00,$0C,$0C,$0C,$FE,$CC,$CC,$CC,$00
       .byte $FC,$06,$06,$FC,$C0,$C0,$FC,$00,$7C,$C6,$C6,$FC,$C0,$C0,$7C,$00
       .byte $30,$30,$18,$18,$0C,$06,$FE,$00,$7C,$C6,$C6,$7C,$C6,$C6,$7C,$00
       .byte $7C,$06,$06,$7E,$C6,$C6,$7C

; ============================================================================
; LFC4F — ТАБЛИЦА ПАЛИТРЫ (продолжение)
; Размер: 12 байт (0x00 × 11, 0x0E)
; ============================================================================

LFC4F: .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$0E

; ============================================================================
; LFC5B — ТАБЛИЦА УКАЗАТЕЛЕЙ НА ЦИФРЫ СЧЁТА
; Размер: 16 байт (0x00-0x0F)
; Значения: 67, 77, 6B, 6F, 65, 73, 82, 7C, 80, 7E, 02, 02, 0E, 0A, 0A, 0A.
;           Указывают на графику цифр в $FC67-$FC82.
; ============================================================================

LFC5B: .byte $67,$77,$6B,$6F,$65,$73,$82,$7C,$80,$7E,$02,$02,$0E,$0A,$0A,$0A
       .byte $0E,$08,$0E,$02,$0E,$02,$06,$02,$0E,$02,$0E,$08,$0E,$04,$04,$0C
       .byte $04,$02,$02,$02,$02,$0E,$0A,$0E,$0A,$0E,$08,$08,$3E,$20,$3E,$20
       .byte $3E,$97,$95,$B5,$D5,$97,$0C,$0A,$0C,$0A,$0C,$E9,$A9,$AB,$AD,$E9
       .byte $77,$51,$57,$54,$57,$25,$25,$25,$25,$75,$17,$14,$57,$54,$B7,$28
       .byte $80,$FE,$E8,$60,$38,$6C,$6C,$7C,$54,$BA,$C6,$00,$22,$22,$3E,$22
       .byte $22,$22,$2A,$36,$E8,$48,$4E,$CA,$4E,$E8,$88,$EE,$2A,$EE

; ============================================================================
; LFCC9 — ТАБЛИЦА Y-ПОЗИЦИЙ ПУЛЬ
; Размер: 40 байт
; Значения: CE, D2, D6, DA, DE, 01, FF, 00, ... (координаты).
; ============================================================================

LFCC9: .byte $CE,$D2,$D6,$DA,$DE,$01,$FF,$00,$FF,$01,$FF,$80,$FF,$01,$FF,$E0
       .byte $FF,$01,$FF,$F8,$FF,$01,$FF,$FE,$FF,$01,$FF,$FF,$FF,$01,$C0,$C0
       .byte $40,$C0,$C0,$C0,$C0,$C0

; ============================================================================
; LFCEF — ТАБЛИЦА ЧАСТОТ ЗВУКА (AUDF0)
; Размер: 16 байт (0x00-0x0F)
; Значения: FF, 0F, FF, 0F, 00, 00, 1F, 14, 0F, 17, 12, 0F, 14, 10, 0D, 0F.
; ============================================================================

LFCEF: .byte $FF,$0F,$FF,$0F,$00,$00,$1F,$14,$0F,$17,$12,$0F,$14,$10,$0D,$0F

; ============================================================================
; LFCFF — ТАБЛИЦА МАСОК (0D = NUSIZ, 04 = CTRLPF)
; Размер: 36 байт
; ============================================================================

LFCFF: .byte $0D,$0D,$0D,$0D,$0D,$0D,$0D,$0D,$0D,$0D,$0D,$0D,$0D,$0D,$0D,$0D
       .byte $0D,$0D,$04,$04,$0D,$0D,$0D,$0D,$04,$04,$04,$0D,$0D,$0D,$0D,$0D
       .byte $0D,$0D,$04,$04

; ============================================================================
; LFD23 — ТАБЛИЦА МАСОК (14, 14, 14, 14, 08, 08, 14, 14, ...)
; Размер: 12 байт
; ============================================================================

LFD23: .byte $14,$14,$14,$14,$08,$08,$14,$14,$08,$08,$14,$00

; ============================================================================
; LFD2F — ТАБЛИЦА МАСОК (03, 00, 03, 00, 03, 00, 03, 03, ...)
; Размер: 30 байт
; ============================================================================

LFD2F: .byte $03,$00,$03,$00,$03,$00,$03,$03,$00,$03,$03,$03,$03,$03,$03,$03
       .byte $00,$03,$03,$03,$00,$03,$03,$03,$00,$03,$03,$03,$03,$03

; ============================================================================
; LFD4D — CORE RENDER KERNEL (универсальный цикл отрисовки)
; Назначение: отрисовка 6 спрайтов через указатели $84-$8F.
; Вход:  $80 — Y (количество строк), $84-$8F — 6 указателей на данные.
; Действие: на каждом сканлайне — LDA ($XX),Y → STA GRP0/GRP1.
;           Цикл DEC $80 → BPL (пока Y >= 0).
; Выход: GRP0/GRP1 обновлены, $80 = 0, стек очищен (RTS).
; Вызывается: 3 раза из главного блока (LF831, LF92D, LF8B6).
; ============================================================================

LFD4D: LDY    $80     
       LDA    ($8E),Y 
       STA    GRP0    
       STA    WSYNC   
       LDA    ($8C),Y 
       STA    GRP1    
       LDA    ($8A),Y 
       STA    GRP0    
       LDA    ($88),Y 
       STA    $81     
       LDA    ($86),Y 
       TAX            
       LDA    ($84),Y 
       TAY            
       LDA    $81     
       STA    GRP1    
       STX    GRP0    
       STY    GRP1    
       STA    GRP0    
       DEC    $80     
       BPL    LFD4D   
       LDX    #$00    
       STX    GRP0    
       STX    GRP1    
       STX    GRP0    
       STA    WSYNC   
       RTS            


; ============================================================================
; LFD80 — ТАБЛИЦА ДАННЫХ СПРАЙТОВ (луноход, взрывы)
; Размер: ~98 байт (до LFDE1)
; Содержит: графику лунохода ($18, $FC, $18, $7E, $81, $81, $7E, $FA).
; ============================================================================

LFD80: .byte $00,$00,$00,$00,$F8,$00,$1E,$00,$00,$00,$00,$CA,$F8,$00,$00,$00
       .byte $00,$78,$00,$DA,$00,$00,$00,$00,$00,$00,$00,$4E,$00,$00,$00,$00
       .byte $00,$00,$1E,$00,$00,$00,$00,$F8,$00,$00,$00,$00,$78,$00,$00,$00
       .byte $00,$7E,$00,$00,$DA,$00,$00,$4E,$00,$98,$00,$00,$00,$1E,$00,$00
       .byte $00,$00,$00,$00,$1E,$00,$00,$00,$78,$00,$00,$C6,$00,$00,$00,$00
       .byte $DA,$00,$00,$00,$00,$DA,$FF,$FF,$FF,$FF,$00,$18,$FC,$18,$7E,$81
       .byte $81,$7E

; ============================================================================
; LFDE2 — ТАБЛИЦА ЦВЕТОВ (4 байта: FA, AA, 0F, 5A)
; ============================================================================

LFDE2: .byte $FA,$AA,$0F,$5A

; ============================================================================
; LFDE6 — ТАБЛИЦА ДЛЯ ОТРИСОВКИ БОРДЮРА (6 байт: 10, 28, 3C, 3E, 7E, 7F)
; ============================================================================

LFDE6: .byte $10,$28,$3C,$3E,$7E,$7F

; ============================================================================
; LFDEC — ТАБЛИЦА СМЕЩЕНИЙ (10 байт: AE, C3, A7, 92, CA, 8B, 74, 53, 6F, 53)
; ============================================================================

LFDEC: .byte $AE,$C3,$A7,$92,$CA,$8B,$74,$53,$6F,$53

; ============================================================================
; LFDF6 — ТАБЛИЦА (10 байт: 05, 06, 00, 05, 07, 00, 01, 02, 00, 0A)
; ============================================================================

LFDF6: .byte $05,$06,$00,$05,$07,$00,$01,$02,$00,$0A

; ============================================================================
; LFE00 — ЦВЕТА ИГРОКОВ И КОНФИГУРАЦИЯ PLAYFIELD
; Размер: 4 байта (F4, FA, FC, FA)
; ============================================================================

LFE00: .byte $F4,$FA,$FC,$FA

; ============================================================================
; LFE04 — ПАЛИТРА ЦВЕТОВ (TIA hues)
; Размер: 4 байта (44, 0E, 72, D6)
; 44 = красно-розовый (луноход), 0E = жёлто-зелёный (НЛО),
; 72 = фиолетовый (рой), D6 = серый (бомбардировщик).
; ============================================================================

LFE04: .byte $44,$0E,$72,$D6

; ============================================================================
; LFE08 — ТАБЛИЦА МАСОК (7 байт: 7F, 40, 20, 10, 08, 04, 02)
; ============================================================================

LFE08: .byte $7F,$40,$20,$10,$08,$04,$02

; ============================================================================
; LFE0F — ГРАФИКА ЦИФР (продолжение) и цветов (до LFE5A)
; ============================================================================

LFE0F: .byte $44,$74,$55,$0E,$95,$C6,$6D,$F8,$00,$00,$10,$18,$3C,$3C,$7E,$7E
       .byte $00,$40,$60,$7E,$FF,$7E,$00,$00,$40,$60,$7E,$7F,$7E,$00,$00,$00
       .byte $00,$00,$00,$00,$00,$00,$00,$00,$20,$14,$4A,$20,$5A,$35,$80,$4A
       .byte $10,$24,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
       .byte $00,$00,$00,$00,$24,$12,$48,$95,$48,$A2,$11,$44

; ============================================================================
; LFE5B — ТАБЛИЦА ДЛЯ ВЗРЫВОВ (16 байт + продолжение)
; ============================================================================

LFE5B: .byte $08,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
       .byte $00,$00,$00,$00,$00,$10,$28,$4A,$14,$4A,$54,$14,$00,$00,$00,$00
       .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
       .byte $00,$18,$3C,$FF,$18,$FF,$3C,$42,$00,$00,$00,$00,$00,$00,$00,$00
       .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$18,$3C,$FF
       .byte $80,$FF,$3C,$42,$18,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
       .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$24,$18,$1C,$3C,$7C,$66,$66
       .byte $24,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
       .byte $00,$00,$00,$00,$09,$42,$25,$15,$92,$4A,$25,$52,$95

; ============================================================================
; LFEE8 — ТАБЛИЦА ЦВЕТОВ (5 байт: 48, 36, 1A, 2C, AA)
; ============================================================================

LFEE8: .byte $48,$36,$1A,$2C,$AA

; ============================================================================
; LFEED — ТАБЛИЦА СМЕЩЕНИЙ (10 байт: 3F, 54, 69, 37, 2A, 37, 2A, DF, 53, 6F)
; ============================================================================

LFEED: .byte $3F,$54,$69,$37,$2A,$37,$2A,$DF,$53,$6F

; ============================================================================
; LFEF7 — ТАБЛИЦА (10 байт: 45, 45, 45, 0D, 55, 0D, 55, 18, 20, 30)
; ============================================================================

LFEF7: .byte $45,$45,$45,$0D,$55,$0D,$55,$18,$20,$30

; ============================================================================
; LFF01 — ТАБЛИЦА (14 байт: 00, 00, 00, 00, 00, 01, 01, 01, 01, 01, 01, 02, 02, 02)
; ============================================================================

LFF01: .byte $00,$00,$00,$00,$00,$01,$01,$01,$01,$01,$01,$02,$02,$02

; ============================================================================
; LFF0F — ТАБЛИЦА (6 байт: 02, 02, 17, 1F, 33, 3B)
; ============================================================================

LFF0F: .byte $02,$02,$17,$1F,$33,$3B

; ============================================================================
; LFF15 — ТАБЛИЦА (5 байт: 00, C3, 0F, 08, 7F)
; ============================================================================

LFF15: .byte $00,$C3,$0F,$08,$7F

; ============================================================================
; LFF1A — БОЛЬШАЯ ТАБЛИЦА (до LFFE0)
; ============================================================================

LFF1A: .byte $40,$10,$48,$48,$80,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
       .byte $4A,$22,$91,$44,$81,$02,$28,$81,$08,$52,$00,$00,$00,$00,$00,$00
       .byte $00,$00,$00,$00,$00,$00,$20,$30,$E8,$E4,$FE,$7C,$82,$92,$10,$00
       .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$20,$70,$E8,$A4
       .byte $FE,$7C,$24,$24,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
       .byte $20,$70,$A8,$E4,$FE,$7C,$00,$48,$48,$00,$00,$00,$00,$00,$00,$00
       .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
       .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$44,$AA,$EE,$44,$10,$28,$38
       .byte $10,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
       .byte $00,$00,$00,$00,$08,$14,$1C,$48,$A0,$E4,$4A,$0E,$04,$00,$00,$00
       .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
       .byte $00,$24,$18,$3C,$3C,$7E,$E7,$C3,$42,$00,$00,$00,$00,$00,$00,$00
       .byte $00,$00,$00,$00,$00,$00,$00

; ============================================================================
; LFFE1 — ТАБЛИЦА (17 байт: 00, 00, 00, 00, 00, 80, 80, 80, ...)
; ============================================================================

LFFE1: .byte $00,$00,$00,$00,$00,$80,$80,$80,$80,$80,$80,$08,$08,$08,$08,$08
       .byte $00

; ============================================================================
; LFFF2 — ПОДПРОГРАММА ПЕРЕКЛЮЧЕНИЯ БАНКОВ (switch to Bank 0)
; Вход:  A = значение для $FFF8.
; Действие: STA $FFF8 (switch to Bank 0) → JMP $F9A9.
; Выход: Bank 0 активен, PC = $F9A9 (в Bank 0).
; ============================================================================

LFFF2: STA    LFFF8   
       JMP    LF9A9   

; ============================================================================
; LFFF8 — ВЕКТОРЫ ПРЕРЫВАНИЙ (NMI, RESET, IRQ)
; NMI:   $0000 (не используется)
; RESET: $F000 (hot-start)
; IRQ:   $D803 (unmapped)
; ============================================================================

LFFF8: .byte $00,$00,$00,$00,$00,$F0,$03,$D8

