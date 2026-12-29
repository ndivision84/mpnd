; Disassembly of /Users/abayrak/Downloads/mpng/work/2600/bank0.bin
; Disassembled Fri Dec 11 01:14:24 2026
; Using DiStella v3.02-SNAPSHOT
;
; СЕССИЯ 28: BANK 0 (INIT, AUDIO, BCD, DATA)
; СЕССИЯ 30: ТАБЛИЦЫ BANK 0
; СЕССИЯ 33: ЗАКРЫТИЕ 8 JSR-ПРОБЕЛОВ
; СЕССИЯ 34: СКРЫТЫЙ КОД LD80E
; Command Line: distella -paf /Users/abayrak/Downloads/mpng/work/2600/bank0.bin 
;

      processor 6502
VSYNC   =  $00
VBLANK  =  $01
WSYNC   =  $02
AUDC1   =  $16
AUDF0   =  $17
AUDF1   =  $18
AUDV0   =  $19
AUDV1   =  $1A
INPT4   =  $3C
SWCHA   =  $0280
SWCHB   =  $0282
INTIM   =  $0284
TIM64T  =  $0296

       ORG $D000
LD000: .byte $01,$01,$FE


; ============================================================================
; START — Точка входа (RESET) в Bank 0
; Вход:  Bank 0 активен, PC = $D003.
; Действие: SEI (запрет прерываний), CLD (сброс BCD), очистка Zero-Page.
;           Инициализация стека ($0199), копирование 17 байт из $DDB3 в $AE.
; Выход: Zero-Page очищен, стек настроен, $AE-$C0 заполнены.
; ============================================================================

START:
       SEI            
       CLD            
       LDX    #$FF    
       LDA    #$00    

; ============================================================================
; LD009 — Очистка Zero-Page (цикл)
; Вход:  X = $FF (начальное значение).
; Действие: STA WSYNC,X (X от $FF до $01), DEX, BNE (цикл).
; Выход: Zero-Page $01-$FF очищен (кроме $00).
; ============================================================================

LD009: STA    WSYNC,X 
       DEX            
       BNE    LD009   
       LDX    #$99    
       TXS            
       LDX    #$11    
       STX    $9A     

; ============================================================================
; LD015 — Копирование данных из ROM в Zero-Page
; Вход:  X = $11 (17 итераций), $DDB3 — источник.
; Действие: LDA $DDB3,X → STA $AE,X → DEX → BNE (цикл).
; Выход: $AE-$C0 заполнены данными из $DDB3.
; ============================================================================

LD015: LDA    LDDB3,X 
       STA    $AE,X   
       DEX            
       BNE    LD015   
       BEQ    LD04E   
       BMI    LD02F   
       LDA    LDFE4,X 
       CLC            
       ADC    $80     
       TAX            
       LDA    LDFA6,X 
       STA    AUDF0   
       STY    AUDV0   

; ============================================================================
; LD02F — Проверка SWCHB и запуск игры
; Вход:  SWCHB (переключатели консоли).
; Действие: LDA SWCHB → AND #$02 (Select) → BNE (если нажат → LD055).
;           LDA $F9 → AND #$10 → BNE (если B&W → LD05B).
;           LDA $F9 → ADC #$30 → CMP #$CF → BCC (wrap).
; Выход: $F9 обновлён, JSR LDCA1 (InitAudio).
; ============================================================================

LD02F: LDX    #$99    
       TXS            
       LDA    SWCHB   
       AND    #$02    
       BNE    LD055   
       LDA    $F9     
       AND    #$10    
       BNE    LD05B   
       LDA    $F9     
       ADC    #$30    
       CMP    #$CF    
       BCC    LD049   
       LDA    #$10    
LD049: STA    $F9     
       JSR    LDCA1   
LD04E: LDA    #$80    
       STA    $AB     
       JMP    LD0CB   
LD055: LDA    $F9     
       AND    #$EF    
       STA    $F9     
LD05B: LDA    SWCHB   
       LSR            
       BCC    LD069   
       LDA    $AD     
       BPL    LD0B7   
       LDA    INPT4   
       BMI    LD0B7   

; ============================================================================
; LD069 — Инициализация новой игры
; Вход:  SWCHB (проверен).
; Действие: LDY #$00 → STY $AD (Game State = 0).
;           LDX #$2C → цикл STY $C8,X (очистка $C8-$F4).
;           JSR LDCA1 (InitAudio), BIT $F9 (проверка B&W).
; Выход: Game State = 0, RAM очищен, аудио инициализировано.
; ============================================================================

LD069: LDY    #$00    
       STY    $AD     
       LDX    #$2C    
LD06F: STY    $C8,X   
       DEX            
       BPL    LD06F   
       STY    $AB     
       LDA    SWCHB   
       STA    $A9     
       LDA    #$40    
       STA    $DD     
       JSR    LDCA1   
       BIT    $F9     
       BVC    LD09B   
       LDA    #$80    
       STA    $EE     
       LDA    #$C0    
       STA    $DD     
       LDX    #$04    
LD090: LDA    LDD2E,X 
       STA    $DF,X   
       DEX            
       BPL    LD090   
       JSR    LDC6C   
LD09B: JSR    LDCBE   
       LDX    #$02    
       TXA            
LD0A1: STA    $F5,X   
       DEX            
       BPL    LD0A1   
       LDA    $EF     
       ORA    #$03    
       STA    $EF     
       LDX    #$01    
LD0AE: LDA    $F8,X   
       AND    #$F0    
       STA    $F8,X   
       DEX            
       BPL    LD0AE   

; ============================================================================
; LD0B7 — Логика Game State (VBLANK)
; Вход:  $AD (Game State), $AB (таймер).
; Действие: BIT $AD → BPL (если бит 7 = 0 → LD10A).
;           DEC $AB → BNE (если таймер не истёк → LD10A).
;           BVC (если бит 6 = 0 → LD0C5), INC $F4 (счётчик).
; Выход: $AD обновлён (смена сложности/режима).
; ============================================================================

LD0B7: BIT    $AD     
       BPL    LD10A   
       DEC    $AB     
       BNE    LD10A   
       BVC    LD0C5   
       INC    $F4     
       BNE    LD10A   
LD0C5: LDA    $AD     
       EOR    #$40    
       AND    #$C0    

; ============================================================================
; LD0CB — Переключение режима и запуск игры
; Вход:  $AD (Game State).
; Действие: JSR LDCC8 (ClearAudioBuffer) → STA $AD (Game State).
;           STY AUDV0/AUDV1 (тишина), STY $C8.
;           AND #$40 → BEQ (если бит 6 = 0 → LD0E6).
;           Иначе — STY $EF, LDA #$4A → STA $D2, LDA #$FE → STA $F4.
; Выход: Game State обновлён, звук сброшен.
; ============================================================================

LD0CB: JSR    LDCC8   
       STA    $AD     
       STY    AUDV0   
       STY    AUDV1   
       STY    $C8     
       AND    #$40    
       BEQ    LD0E6   
       STY    $EF     
       LDA    #$4A    
       STA    $D2     
       LDA    #$FE    
       STA    $F4     
       BMI    LD10A   
LD0E6: LDA    $F9     
       AND    #$20    
       BEQ    LD0EF   
       JSR    LDC0D   
LD0EF: LDY    #$00    
       STY    $EF     
       LDA    $EE     
       AND    #$40    
       STA    $EE     
       LDX    #$04    
LD0FB: STY    $F0,X   
       DEX            
       BPL    LD0FB   
       JSR    LDCBE   
       DEY            
       STY    $F6     
       STY    $F5     
       STY    $F7     
LD10A: LDA    $C8     
       BPL    LD15A   
       LDA    $E4     
       BPL    LD15D   
       LDA    $AC     
       AND    #$0F    
       BNE    LD15A   
       LDA    $E4     
       CLC            
       ADC    #$20    
       STA    $E4     
       BMI    LD15A   
       LDX    #$04    
LD123: LDA    $F5,X   
       AND    #$0C    
       LSR            
       LSR            
       STA    $80     
       LDA    $F0,X   
       SEC            
       SBC    $80     
       STA    $F0,X   
       DEX            
       BPL    LD123   
       LDA    $F9     
       AND    #$20    
       BEQ    LD146   
       LDA    $DB     
       AND    #$07    
       BEQ    LD146   
       JSR    LDC0D   
       BMI    LD14C   
LD146: LDA    $EC     
       AND    #$07    
       BEQ    LD16A   
LD14C: DEC    $EC     
LD14E: LDA    #$7F    
       STA    $AB     
       JSR    LDCC8   
       STY    $AD     
       JMP    LD09B   
LD15A: JMP    LD1EA   
LD15D: DEC    $AB     
       BNE    LD15A   
       LDA    $F8     
       AND    #$30    
       BNE    LD173   
       JMP    LD1E8   
LD16A: LDA    #$00    
       STA    $A9     
       LDA    #$C0    
       JMP    LD0CB   
LD173: AND    #$10    
       BNE    LD1D8   
       LDA    $EF     
       LDX    #$00    
       STX    $E5     
LD17D: CMP    LDD39,X 
       BEQ    LD185   
       INX            
       BPL    LD17D   
LD185: LDY    #$01    
       STX    $80     
       LDA    $EE     
       BPL    LD18F   
       LDX    #$05    
LD18F: LDA    $EE     
       AND    #$1F    
       BNE    LD1AE   
       SED            
       LDA    LDD33,X 
       SEC            
       SBC    $ED     
       BCC    LD1AD   
       DEY            
       JSR    LDBCC   
       LDA    #$10    
       BIT    $EE     
       BPL    LD1AA   
       LDA    #$20    
LD1AA: JSR    LDBCC   
LD1AD: CLD            
LD1AE: LDA    $F8     
       ORA    LDD6C,Y 
       STA    $F8     
       INY            
       TYA            
       STA    $E8     
       LDX    $80     
       CPX    #$04    
       BNE    LD1D5   
       JSR    LDC6C   
       LDA    #$50    
       JSR    LDBCC   
       LDX    $EE     
       BPL    LD1D0   
       LDA    #$50    
       JSR    LDBCC   
LD1D0: TXA            
       ORA    #$80    
       STA    $EE     
LD1D5: JMP    LD14E   
LD1D8: LDA    #$02    
       STA    $F8     
       LDA    $EE     
       AND    #$E0    
       STA    $EE     
       LDA    #$00    
       STA    $E5     
       STA    $ED     
LD1E8: STA    $C8     
LD1EA: LDX    #$00    
       LDA    $AD     
       BMI    LD21F   
       LDY    $E6     
       BEQ    LD21F   
       LDA    $AC     
       AND    LDF72,Y 
       BNE    LD21F   
       LDA    $E7     
       INC    $E7     
       CMP    LDF63,Y 
       BNE    LD20C   
       STX    $E7     
       STX    $E6     
       STX    AUDV1   
       BEQ    LD21F   
LD20C: ADC    LDF68,Y 
       TAX            
       LDA    LDF35,X 
       STA    AUDV1   
       LDA    LDF78,X 
       STA    AUDF1   
       LDA    LDF6D,Y 
       STA    AUDC1   
LD21F: INC    $AC     
       LDA    $C8     
       AND    #$03    
       TAY            
       LDA    $C8     
       CLC            
       BPL    LD230   
       ADC    LD000,Y 
       BMI    LD256   
LD230: ADC    LDD03,Y 
       CMP    #$50    
       BNE    LD256   
       LDA    $EE     
       AND    #$10    
       BNE    LD254   
       SED            
       LDA    $ED     
       CLC            
       ADC    #$01    
       STA    $ED     
       LDA    $EE     
       TAY            
       AND    #$E0    
       STA    $EE     
       TYA            
       ADC    #$00    
       ORA    $EE     
       STA    $EE     
       CLD            
LD254: LDA    #$00    
LD256: STA    $C8     
       LDA    #$00    
       BIT    $AD     
       BVS    LD26E   
       BPL    LD268   
       LDX    $EF     
       BNE    LD282   
       LDA    #$01    
       BPL    LD282   
LD268: LDX    $C8     
       BPL    LD271   
       STA    $86     
LD26E: JMP    LD3A1   
LD271: LDA    $D6     
       BNE    LD2AC   
       LDA    SWCHA   
       BIT    $EE     
       BVS    LD280   
       LSR            
       LSR            
       LSR            
       LSR            
LD280: EOR    #$0F    
LD282: STA    $81     
       LSR            
       LSR            
       LDY    #$02    
       LSR            
       BCS    LD296   
       LSR            
       BCS    LD298   
       LDA    $E4     
       CMP    #$08    
       BCC    LD298   
       BEQ    LD297   
LD296: DEY            
LD297: DEY            
LD298: LDA    $AC     
       AND    #$03    
       BNE    LD2AC   
       LDA    $E4     
       CLC            
       ADC    LDDA9,Y 
       BMI    LD2AC   
       CMP    #$19    
       BCS    LD2AC   
       STA    $E4     
LD2AC: LDA    $E4     
       TAY            
       LSR            
       LSR            
       STA    $82     
       STA    $86     
       LSR            
       TAX            
       LDA    $AC     
       LSR            
       BCC    LD2D2   
       LDA    $AC     
       BIT    $AD     
       BMI    LD2C6   
       BIT    $A9     
       BMI    LD2CB   
LD2C6: AND    LDCE8,X 
       BPL    LD2CE   
LD2CB: AND    LDCEC,Y 
LD2CE: CMP    #$01    
       BNE    LD338   
LD2D2: LDX    $D7     
       INX            
       LDY    #$FF    
       STY    $86     
       LDY    $D8     
       BEQ    LD2DF   
       DEC    $D8     
LD2DF: CPX    #$A0    
       BNE    LD336   
       STX    $86     
       LDA    $EF     
       AND    #$03    
       TAY            
       LDA    $EF     
       CLC            
       ADC    LDD5F,Y 
       STA    $EF     
       CPY    #$02    
       BNE    LD324   
       CMP    #$14    
       BEQ    LD30A   
       CMP    #$28    
       BEQ    LD30A   
       CMP    #$3C    
       BEQ    LD30A   
       CMP    #$50    
       BEQ    LD30A   
       CMP    #$68    
       BCC    LD319   
LD30A: JSR    LDC57   
       STA    $AB     
       LDA    #$03    
       STA    $E8     
       LDA    #$20    
       ORA    $F8     
       STA    $F8     
LD319: LDX    #$04    
LD31B: LDA    $F5,X   
       AND    #$F3    
       STA    $F5,X   
       DEX            
       BPL    LD31B   
LD324: LDX    #$04    
LD326: LDY    $F5,X   
       DEY            
       TYA            
       AND    #$03    
       CMP    #$03    
       BEQ    LD332   
       STY    $F5,X   
LD332: DEX            
       BPL    LD326   
       INX            
LD336: STX    $D7     
LD338: LDA    $AC     
       AND    #$07    
       BNE    LD362   
       LSR    $81     
       LDA    $D6     
       BNE    LD34B   
       BCC    LD362   
       LDA    #$02    
       JSR    LDCB3   
LD34B: LDA    $C9     
       TAY            
       LDX    $82     
       CLC            
       ADC    LDD05,X 
       INY            
       TAX            
       LDA    LDD16,X 
       ADC    $D6     
       BNE    LD35E   
       TAY            
LD35E: STA    $D6     
       STY    $C9     
LD362: LDA    $EE     
       ROL            
       ROL            
       ROL            
       AND    #$01    
       TAX            
       LDA    INPT4,X 
       BMI    LD397   
       BCS    LD3A7   
       LDA    $EE     
       ORA    #$20    
       STA    $EE     
       LDX    $CB     
       CPX    #$04    
       BCS    LD3A7   
       LDA    $D1     
       AND    #$03    
       BNE    LD3A7   
       LDA    #$01    
       JSR    LDCB3   
       LDA    #$01    
       ORA    $D1     
       STA    $D1     
       LDA    $E4     
       ADC    #$24    
       STA    $A4,X   
       INC    $CB     
       BNE    LD3A7   
LD397: LDA    $EE     
       AND    #$DF    
       STA    $EE     
       LDA    #$00    
       STA    $AA     
LD3A1: LDA    $CD     
       BNE    LD3D1   
       BEQ    LD3EC   
LD3A7: LDA    $CD     
       BEQ    LD3B1   
       LDA    #$01    
       STA    $AA     
       BNE    LD3D1   
LD3B1: LDA    $D3     
       ORA    $AA     
       BNE    LD3EC   
       LDA    #$81    
       STA    $AA     
       LDA    #$01    
       JSR    LDCB3   
       LDA    $E4     
       CLC            
       ADC    #$30    
       STA    $CC     
       LDA    $D6     
       LSR            
       CLC            
       ADC    #$01    
       STA    $CD     
       BNE    LD3EC   
LD3D1: INC    $CC     
       LDA    $AC     
       AND    #$07    
       BNE    LD3DB   
       INC    $CC     
LD3DB: LDA    $E4     
       AND    #$1F    
       CLC            
       ADC    #$58    
       CMP    $CC     
       BCS    LD3EC   
       LDX    #$00    
       STX    $CD     
       STX    $CC     
LD3EC: LDA    $EF     
       AND    #$7C    
       LSR            
       STA    $80     
       LSR            
       ADC    $80     
       BIT    $EE     
       BPL    LD3FC   
       ADC    #$4E    
LD3FC: STA    $93     
       LDA    $EF     
       AND    #$03    
       CMP    #$03    
       BNE    LD40C   
       DEC    $93     
       LDA    #$00    
       BEQ    LD414   
LD40C: ADC    $93     
       STA    $93     
       TAX            
       LDA    LDDC5,X 
LD414: STA    $97     
       BIT    $86     
       BVS    LD43B   
       BPL    LD43B   
       AND    #$20    
       BEQ    LD42F   
       INC    $F3     
       LDY    $F3     
       LDA    LDE60,Y 
       STA    $D2     
       LDA    $F8     
       ADC    #$04    
       STA    $F8     
LD42F: BIT    $97     
       BVC    LD43B   
       INC    $F4     
       LDA    $F9     
       ADC    #$04    
       STA    $F9     
LD43B: BIT    $97     
       LDA    $97     
       AND    #$80    
       STA    $97     
       BVC    LD44C   
       LDY    $F4     
       ORA    LDE90,Y 
       STA    $97     
LD44C: DEC    $93     
       LDA    $AC     
       LSR            
       BCC    LD45C   
       LSR            
       BCS    LD45C   
       LSR            
       BCC    LD45F   
       JMP    LD487   
LD45C: JMP    LD55C   
LD45F: LDA    $C8     
       BMI    LD484   
       LDX    #$11    
LD465: STX    $81     
       CLC            
       ROR    $AE,X   
       DEX            
       ROL    $AE,X   
       DEX            
       LDA    $AE,X   
       ROR            
       STA    $AE,X   
       AND    #$08    
       BEQ    LD481   
       LDY    $81     
       LDA    #$80    
       ORA.wy $00AE,Y 
       STA.wy $00AE,Y 
LD481: DEX            
       BPL    LD465   
LD484: JMP    LD5F7   
LD487: LDA    $D2     
       AND    #$03    
       STA    $87     
       LDA    $D2     
       LSR            
       LSR            
       TAX            
       AND    #$07    
       STA    $88     
       TXA            
       LSR            
       LSR            
       LSR            
       STA    $89     
       LDA    #$00    
       STA    $80     
       LDX    #$05    
LD4A2: LDA    $FA,X   
       AND    #$23    
       TAY            
       CMP    #$03    
       BNE    LD4AD   
       INC    $80     
LD4AD: STA    $8A,X   
       DEX            
       BPL    LD4A2   
       INX            
LD4B3: STX    $81     
       LDA    $87,X   
       BEQ    LD503   
       CMP    $80     
       BCC    LD4BF   
       BNE    LD50A   
LD4BF: LDA    #$05    
       JSR    LDCB3   
       JSR    LDBAC   
       TAY            
       AND    #$07    
       TAX            
       BPL    LD4D4   
LD4CD: LDA    $8A,X   
       CMP    #$03    
       BEQ    LD4DC   
       INX            
LD4D4: CPX    #$06    
       BCC    LD4CD   
       LDX    #$00    
       BEQ    LD4CD   
LD4DC: LDA    $81     
       STA    $8A,X   
       TYA            
       LSR            
       LSR            
       TXA            
       ROL            
       TAY            
       LDA    LDD4C,Y 
       STA    $C2,X   
       TYA            
       AND    #$01    
       TAY            
       LDA    $81     
       ORA    LDDB1,Y 
       STA    $FA,X   
       LDA    LD069,Y 
       STA    $9B,X   
       DEC    $80     
       LDX    $81     
       DEC    $87,X   
       BNE    LD4BF   
LD503: LDX    $81     
       INX            
       CPX    #$03    
       BCC    LD4B3   
LD50A: LDA    $89     
       ASL            
       ASL            
       ASL            
       ORA    $88     
       ASL            
       ASL            
       ORA    $87     
       STA    $D2     
       JMP    LD5F7   
LD51A: LDA    $AC     
       AND    #$07    
       CMP    #$02    
       BNE    LD544   
       LDA    $82     
       CLC            
       ADC    #$08    
       STA    $82     
       AND    #$20    
       BEQ    LD557   
       BNE    LD544   
LD52F: LDA    $82     
       AND    #$04    
       LSR            
       LSR            
       TAY            
       LDA    $9B,X   
       BVS    LD547   
       ADC    LDD1A,Y 
       STA    $9B,X   
       CMP    LD069,Y 
       BEQ    LD557   
LD544: JMP    LD5ED   
LD547: ADC    LDD1A,Y 
       STA    $9B,X   
       CMP    LDD3E,Y 
       BNE    LD544   
       LDA    $82     
       AND    #$3F    
       BPL    LD559   
LD557: LDA    #$03    
LD559: JMP    LD5EF   
LD55C: BIT    $F9     
       BVC    LD569   
       LDA    $AC     
       AND    #$07    
       BNE    LD569   
       JMP    LD5F7   
LD569: LDX    #$05    
LD56B: LDA    $FA,X   
       STA    $82     
       LDA    #$20    
       BIT    $82     
       BNE    LD51A   
       BMI    LD52F   
       BVS    LD52F   
       LDA    $82     
       AND    #$03    
       CMP    #$03    
       BEQ    LD5F1   
       LDA    $82     
       LSR            
       LSR            
       STA    $81     
       AND    #$02    
       BEQ    LD5B4   
       TXA            
       ASL            
       STA    $80     
       LDA    $81     
       AND    #$01    
       ADC    $80     
       TAY            
       LDA    LDD4C,Y 
       CMP    $C2,X   
       BNE    LD5A8   
       LDA    $82     
       EOR    #$0C    
       STA    $82     
       LSR            
       LSR            
       TAY            
       BPL    LD5E5   
LD5A8: LDA    $C2,X   
       LDY    $81     
       CLC            
       ADC    LDD18,Y 
       STA    $C2,X   
       BNE    LD5ED   
LD5B4: LDA    $9B,X   
       CMP    #$08    
       BEQ    LD5DB   
       CMP    #$86    
       BNE    LD5C2   
       LDA    #$08    
       BNE    LD5DB   
LD5C2: AND    #$1F    
       CMP    #$07    
       BNE    LD5E3   
       JSR    LDBAC   
       AND    #$07    
       TAY            
       LDA    $81     
       LSR            
       BCC    LD5D8   
       LDA    LDD09,Y 
       BPL    LD5DB   
LD5D8: LDA    LDD0E,Y 
LD5DB: ORA    $82     
       STA    $82     
       AND    #$08    
       BNE    LD5ED   
LD5E3: LDY    $81     
LD5E5: LDA    LDD1A,Y 
       CLC            
       ADC    $9B,X   
       STA    $9B,X   
LD5ED: LDA    $82     
LD5EF: STA    $FA,X   
LD5F1: DEX            
       BMI    LD5F7   
       JMP    LD56B   
LD5F7: LDA    $D7     
       LSR            
       LSR            
       LSR            
       CLC            
       ADC    #$01    
       ADC    #$14    
       STA    $89     
       ADC    #$14    
       STA    $92     
       LDA    $E4     
       ADC    #$2C    
       STA    $88     
       LDX    $CC     
       BEQ    LD613   
       INX            
       INX            
LD613: DEX            
       STX    $87     
       LDX    #$02    
       BIT    $F9     
       BPL    LD621   
       DEX            
       LDY    #$FF    
       STY    $96     
LD621: STX    $80     
       LDA    LDCE2,X 
       STA    $81     
       LDA    LDCE5,X 
       STA    $82     
       LDY    #$FF    
       STY    $91     
       STY    $83     
       INY            
       STY    $8F     
       LDA    $F5,X   
       TAY            
       AND    LDD7C,X 
       LSR            
       LSR            
       LSR            
       LSR            
       STA    $8A     
       TYA            
       AND    #$03    
       STA    $84     
       ADC    $93     
       TAY            
       LDA    LDDC5,Y 
       AND    LDDA6,X 
       BNE    LD655   
       JMP    LD71B   
LD655: LDA    LDDC5,Y 
       AND    LDD6F,X 
       ORA    $97     
       STA    $97     
       LDY    $F0,X   
       LDA    ($81),Y 
       TAY            
       LSR            
       LSR            
       LSR            
       CLC            
       LDX    $84     
       ADC    LDD72,X 
       STA    $90     
       TYA            
       AND    #$07    
       TAX            
       ASL            
       ASL            
       TAY            
       LDA    LDD58,X 
       STA    $8E     
       LDX    #$00    
LD67D: LDA    $90     
       CLC            
       ADC    LDD72,Y 
       CMP    $92     
       BCS    LD68D   
       INC    $83     
       CMP    $89     
       BCS    LD69A   
LD68D: LSR    $8A     
       JMP    LD704   
LD692: DEX            
       LDA    $8B,X   
       INX            
       STA    $8B,X   
       BPL    LD704   
LD69A: DEC    $83     
       LSR    $8A     
       BCS    LD692   
       STA    $8B,X   
       STX    $85     
       STA    $82     
       ADC    #$EC    
       ASL            
       ASL            
       ASL            
       SEC            
       SBC    $D7     
       STA    $84     
       JSR    LDC1B   
       BMI    LD6C2   
       LDA    $97     
       AND    LDD6F,X 
       BEQ    LD6BF   
       INX            
       INX            
       INX            
LD6BF: JSR    LDBB8   
LD6C2: LDX    $85     
       LDA    $84     
       JSR    LDC7A   
       BNE    LD6EB   
       INX            
       LDA    #$04    
       JSR    LDCB3   
       LDA    $97     
       AND    #$10    
       BEQ    LD6D8   
       INX            
LD6D8: TXA            
       JSR    LDBCC   
       LDX    $85     
       LDA    LDD2B,X 
       LDX    $80     
       ORA    $F5,X   
       STA    $F5,X   
       LDX    $85     
       BPL    LD704   
LD6EB: LDX    $85     
       LDA    $82     
       INC    $91     
       BEQ    LD6FC   
       DEX            
       SEC            
       SBC    $8B,X   
       STA    $8F     
       INX            
       BPL    LD704   
LD6FC: SEC            
       SBC    #$14    
       ASL            
       ASL            
       ASL            
       STA    $81     
LD704: INY            
       INX            
       CPX    $8E     
       BCS    LD713   
       LDA    #$FF    
       STA    $83     
       BPL    LD713   
       JMP    LD67D   
LD713: LDA    $91     
       BPL    LD747   
       LDA    $83     
       BMI    LD743   
LD71B: LDX    $80     
       LDA    LDD7C,X 
       EOR    #$FF    
       AND    $F5,X   
       STA    $F5,X   
       AND    #$03    
       CMP    #$02    
       BEQ    LD743   
       INC    $F5,X   
       ADC    $93     
       TAY            
       INY            
       LDA    LDDC5,Y 
       AND    LDDA6,X 
       BEQ    LD743   
       INC    $F0,X   
       LDA    $F5,X   
       CLC            
       ADC    #$04    
       STA    $F5,X   
LD743: LDA    #$FF    
       BMI    LD752   
LD747: LDA    $8F     
       CLC            
       ADC    $91     
       TAY            
       LDA    $81     
       ORA    LDDAA,Y 
LD752: LDX    $80     
       STA    $94,X   
       DEX            
       BMI    LD75C   
       JMP    LD621   
LD75C: LDY    #$00    
       LDA    $C8     
       BMI    LD772   
       LDA    $D8     
       BEQ    LD772   
       LDX    #$02    
       STX    $80     
       JSR    LDC1B   
       BMI    LD772   
       JSR    LDBB8   
LD772: LDA    $97     
       AND    #$07    
       BEQ    LD7D4   
       AND    #$04    
       BNE    LD782   
       LDA    #$10    
       STA    $D5     
       BNE    LD7D4   
LD782: LDA    $E4     
       CLC            
       ADC    #$36    
       STA    $81     
       LDX    $D5     
       BEQ    LD7D4   
       CPX    $81     
       BNE    LD7A1   
       LDA    $AB     
       BNE    LD79D   
       LDA    $AC     
       AND    #$7F    
       ORA    #$10    
       STA    $AB     
LD79D: DEC    $AB     
       BNE    LD7AA   
LD7A1: INX            
       CPX    #$A0    
       BNE    LD7A8   
       TYA            
       TAX            
LD7A8: STX    $D5     
LD7AA: TXA            
       STY    $80     
       JSR    LDC7A   
       BNE    LD7C5   
       STA    $D5     
       LDA    #$04    
       JSR    LDCB3   
       JSR    LDBAC   
       AND    #$03    
       TAX            
       LDA    LDD6E,X 
       JSR    LDBCC   
LD7C5: LDA    $D5     
       LDX    #$03    
       BIT    $F9     
       BPL    LD7CF   
       LDX    #$00    
LD7CF: STX    $80     
       JSR    LDC1B   
LD7D4: LDA    INTIM   
       BNE    LD7D4   
       LDA    #$02    
       STA    WSYNC   
       STA    VSYNC   
       STA    VBLANK  
       LDA    $AC     
       LSR            
       LDA    $C8     
       AND    #$03    
       ROL            
       TAX            
       LDA    LDCD6,X 
       STA    $80     
       LDA    LDCDC,X 
       STA    $81     
       LDX    #$06    
LD7F6: LDA    $A1,X   
       LDA    $A1,X   
       LDA    $A1,X   
       STA    $89,X   
       DEX            
       BPL    LD7F6   
       INX            
       LDA    #$36    
       STA    WSYNC   
       STX    VSYNC   
       STA    TIM64T  
       JMP.ind ($0080)
; ============================================================================
; LD80E — СКРЫТЫЙ БЛОК ЛОГИКИ (Game Loop / VBLANK Update)
; ВНИМАНИЕ: Distella ошибочно пометила этот блок как .byte (данные),
; потому что не смогла отследить косвенный переход JMP.ind ($0080) из LD7FB.
; 
; Фактически здесь находится код (подтверждено дизассемблированием в radare2).
; 
; Что здесь находится:
; 1. Обработка ввода/состояния (LDA $F6, LDA $F5).
; 2. Расчет скроллинга и позиций (LSR $CE, ROR $CF — 16-битный сдвиг).
; 3. Проверка коллизий с использованием таблиц LDD58, LDD72 (хитбоксы).
; 4. Цикл обновления 6 объектов (LDX #$05, LDA $FA,X — проверка Y-координат).
; 5. Обновление таймеров ($CA, $CB, $D1, $D0).
; ============================================================================
LD80E: .byte $A5,$F6,$30,$69,$A5,$F5,$AA,$29,$7F,$85,$F5,$8A,$29,$80,$46,$CE
       .byte $66,$CF,$6A,$85,$80,$29,$40,$F0,$4C,$C6,$CA,$A4,$D4,$10,$46,$A5
       .byte $CA,$AA,$09,$80,$C5,$D4,$D0,$3D,$B5,$A1,$85,$81,$A5,$94,$C9,$FF
       .byte $F0,$2B,$29,$F8,$38,$E5,$D7,$85,$82,$A5,$94,$29,$07,$AA,$BC,$58
       .byte $DD,$88,$0A,$0A,$AA,$BD,$72,$DD,$0A,$0A,$0A,$65,$82,$69,$05,$C5
       .byte $81,$90,$06,$E9,$0D,$C5,$81,$90,$08,$E8,$88,$10,$E8,$A5,$81,$85
       .byte $D8,$A0,$00,$84,$D4,$A5,$80,$29,$80,$05,$F5,$85,$F5,$06,$D1,$26
       .byte $D0,$90,$06,$C6,$CB,$A9,$FF,$85,$8C,$4C,$C0,$D8,$A5,$C8,$30,$08
       .byte $C6,$9A,$D0,$04,$A9,$A0,$85,$9A,$A5,$D7,$C9,$06,$B0,$24,$A5,$97
       .byte $29,$80,$F0,$1E,$A2,$05,$B5,$FA,$29,$20,$D0,$10,$B5,$FA,$29,$03
       .byte $09,$80,$B4,$9B,$C0,$50,$B0,$02,$09,$04,$95,$FA,$CA,$10,$E7,$E8
       .byte $86,$D2,$A5,$AD,$30,$14,$A6,$CA,$24,$F9,$10,$06,$E0,$01,$90,$11
       .byte $B0,$08,$A5,$EE,$10,$07,$E0,$03,$90,$07,$4C,$FC,$DA,$E0,$02,$B0
       .byte $F9,$20,$AC,$DB,$29,$07,$C9,$05,$90,$02,$E9,$05,$AA,$86,$80,$B5
       .byte $FA,$A8,$29,$E8,$D0,$E4,$98,$29,$03,$85,$83,$F0,$0C,$C9,$03,$F0
       .byte $D9,$B5,$9B,$C9,$64,$B0,$D3,$90,$10,$B5,$9B,$C9,$74,$B0,$CB,$C9
       .byte $50,$90,$C7,$A5,$D8,$05,$D4,$D0,$C1,$98,$29,$04,$4A,$4A,$85,$81
       .byte $8A,$0A,$65,$81,$A8,$4A,$4A,$4A,$AA,$B5,$CE,$39,$20,$DD,$D0,$5E
       .byte $B5,$CE,$19,$20,$DD,$95,$CE,$A5,$CE,$85,$82,$A5,$CF,$85,$81,$A2
       .byte $00,$B9,$40,$DD,$A8,$F0,$0A,$26,$81,$26,$82,$90,$01,$E8,$88,$D0
       .byte $F6,$86,$82,$E0,$02,$F0,$0F,$A2,$02,$A0,$01,$B9,$89,$00,$95,$89
       .byte $88,$CA,$E4,$82,$D0,$F5,$A6,$80,$B5,$9B,$18,$69,$04,$A6,$82,$95
       .byte $89,$E6,$CA,$A4,$83,$D0,$0B,$A4,$D4,$30,$07,$8A,$09,$80,$85,$D4
       .byte $30,$0C,$A5,$D4,$10,$08,$29,$7F,$C5,$82,$90,$02,$E6,$D4,$4C,$FC
       .byte $DA,$A2,$03,$B5,$CE,$95,$80,$CA,$10,$F9,$86,$84,$86,$85,$A0,$00
       .byte $06,$81,$26,$80,$90,$06,$E6,$84,$A6,$84,$94,$A1,$06,$83,$26,$82
       .byte $90,$06,$E6,$85,$A6,$85,$94,$A4,$C8,$C0,$10,$90,$E3,$A6,$84,$30
       .byte $CD,$A4,$85,$30,$C9,$B5,$A1,$D9,$A4,$00,$90,$10,$F0,$13,$E9,$01
       .byte $D9,$A4,$00,$F0,$0C,$90,$05,$C6,$84,$4C,$BB,$D9,$C6,$85,$4C,$BB
       .byte $D9,$B5,$89,$38,$F9,$8C,$00,$F0,$08,$C9,$01,$F0,$04,$C9,$FF,$D0
       .byte $EB,$A9,$FF,$95,$89,$99,$8C,$00,$B5,$A1,$A8,$4A,$4A,$4A,$AA,$B9
       .byte $99,$DD,$49,$FF,$35,$CE,$95,$CE,$A6,$85,$B5,$A4,$A8,$4A,$4A,$4A
       .byte $AA,$B9,$99,$DD,$49,$FF,$35,$D0,$95,$D0,$C6,$84,$C6,$CA,$C6,$CB
       .byte $10,$BA,$A2,$FF,$86,$81,$86,$80,$E8,$86,$86,$A5,$D0,$85,$82,$0A
       .byte $0A,$0A,$0A,$85,$83,$A5,$D1,$85,$84,$A2,$03,$86,$85,$A5,$86,$4A
       .byte $AA,$16,$82,$E6,$81,$90,$6D,$E6,$80,$A9,$FE,$85,$90,$A6,$86,$B5
       .byte $FA,$29,$03,$C9,$03,$F0,$54,$A4,$81,$B5,$C2,$D9,$8D,$DD,$B0,$09
       .byte $69,$09,$D9,$8D,$DD,$90,$44,$B0,$06,$C8,$D9,$8D,$DD,$B0,$3C,$A4
       .byte $80,$B5,$9B,$D9,$8C,$00,$F0,$09,$B0,$31,$69,$09,$D9,$8C,$00,$90
       .byte $2A,$A9,$FF,$99,$8C,$00,$A9,$03,$20,$B3,$DC,$A9,$03,$35,$FA,$A8
       .byte $B9,$77,$DD,$20,$CC,$DB,$A9,$2B,$95,$FA,$C6,$CB,$8A,$4A,$4A,$AA
       .byte $A4,$81,$B9,$99,$DD,$49,$FF,$35,$D0,$95,$D0,$E6,$90,$F0,$05,$A6
       .byte $86,$E8,$10,$9B,$A6,$85,$CA,$30,$03,$4C,$39,$DA,$A6,$86,$E8,$E8
       .byte $86,$86,$E0,$06,$B0,$03,$4C,$37,$DA,$24,$C8,$30,$31,$A0,$00,$A5
       .byte $F5,$10,$14,$C8,$A5,$D6,$C9,$07,$B0,$0D,$20,$EE,$DB,$10,$08,$A5
       .byte $F5,$29,$7F,$85,$F5,$10,$15,$A5,$CF,$4A,$90,$12,$C8,$A5,$D6,$F0
       .byte $0D,$20,$EE,$DB,$10,$08,$A5,$CF,$29,$FE,$85,$CF,$C6,$CA,$A2,$00
       .byte $A0,$FF,$B5,$89,$30,$04,$C8,$99,$A1,$00,$E8,$E0,$03,$D0,$02,$A0
       .byte $02,$E0,$07,$90,$ED,$A5,$97,$29,$10,$F0,$3D,$A5,$C8,$30,$39,$A5
       .byte $F6,$10,$53,$A5,$87,$C5,$A1,$90,$14,$69,$FB,$C5,$A1,$B0,$0E,$A5
       .byte $CD,$C9,$01,$D0,$08,$A9,$00,$85,$CD,$85,$CC,$F0,$15,$A5,$88,$C5
       .byte $A1,$90,$18,$E9,$0E,$C5,$A1,$B0,$12,$A5,$D6,$C9,$06,$B0,$0C,$20
       .byte $43,$DC,$A5,$F6,$29,$7F,$85,$F6,$4C,$A9,$DB,$A6,$A1,$CA,$A5,$E4
       .byte $4A,$4A,$4A,$A8,$A5,$AC,$39,$E8,$DC,$C9,$01,$D0,$01,$CA,$E0,$1E
       .byte $90,$E0,$86,$A1,$D0,$35,$A5,$94,$C9,$FF,$F0,$2F,$29,$F8,$38,$E5
       .byte $D7,$30,$28,$85,$80,$A5,$AC,$29,$3F,$F0,$08,$C9,$15,$F0,$04,$C9
       .byte $2A,$D0,$18,$A5,$E4,$18,$69,$2D,$C5,$80,$B0,$0F,$A5,$80,$69,$FD
       .byte $85,$A1,$A5,$F6,$09,$80,$85,$F6,$4C,$21,$DB,$4C,$F2,$DF
; ============================================================================
; LDBAC — RNG (Генератор случайных чисел)
; Назначение: псевдослучайные числа для рандомизации очков.
; Вход:  $C0/$C1 (состояние RNG), $AC (счётчик кадров).
; Действие: LDA $C0 → TAY → ADC $AC → ADC $C1 → STA $C0 → STY $C1.
;           Это LFSR: старое значение ($C1) + счётчик кадров ($AC) → новое ($C0).
; Выход: $C0/$C1 обновлены, A = новое случайное число (0-255).
; Использование: Enemy Car даёт 500/800/1000 очков (рандом).
; ============================================================================
LDBAC: LDA    $C0     
       TAY            
       ADC    $AC     
       ADC    $C1     
       STA    $C0     
       STY    $C1     
       RTS            

; ============================================================================
; LDBB8 — BCD-СЧЁТ (начисление очков через BCD)
; Назначение: добавление очков в BCD-формате (десятичный).
; Вход:  A = значение для добавления, $E4 (сегмент), $AD (Game State).
; Действие: LDA $E4 → ORA $AD → BMI LDBEC (если Game Over → выход).
;           LDA LDD67,X → CLC → SED (BCD) → ADC $EC → STA $EC.
;           LDA LDD84,X → BPL LDBCE (если отрицательное → LDBCC).
; Выход: $EC (громкость/счёт) обновлён в BCD.
; ============================================================================
LDBB8: LDA    $E4     
       ORA    $AD     
       BMI    LDBEC   
       LDA    LDD67,X 
       CLC            
       SED            
       ADC    $EC     
       STA    $EC     
       LDA    LDD84,X 
       BPL    LDBCE   

; ============================================================================
; LDBCC — BCD ADD (BCD-арифметика для счёта)
; Вход:  A = значение для добавления, $AD (Game State), $EA/$EB/$EC (счёт).
; Действие: SED (включить BCD), CLC, ADC $EB → STA $EB.
;           Если перенос — ADC $EA → STA $EA.
;           CMP #$01 / #$03 / #$05 → INC $EC (Extra Life на 10k/30k/50k).
;           CLD (выключить BCD).
; Выход: Счёт обновлён, возможна бонусная жизнь.
; ============================================================================

LDBCC: SED            
       CLC            
LDBCE: BIT    $AD     
       BMI    LDBEC   
       ADC    $EB     
       STA    $EB     
       BCC    LDBEC   
       LDA    #$00    
       ADC    $EA     
       STA    $EA     
       CMP    #$01    
       BEQ    LDBEA   
       CMP    #$03    
       BEQ    LDBEA   
       CMP    #$05    
       BNE    LDBEC   
LDBEA: INC    $EC     
LDBEC: CLD            
       RTS            

LDBEE: .byte $84,$82,$A5,$CA,$38,$E5,$82,$AA,$A5,$88,$69,$00,$D5,$89,$90,$0C
       .byte $69,$F1,$D5,$89,$B0,$06,$A9,$FF,$95,$89,$30,$39,$A9,$00,$60

; ============================================================================
; LDC0D — AUDIO SWAP BUFFERS (обмен буферов)
; Вход:  $D9-$EA (текущие), $EA-$FB (следующие).
; Действие: LDX #$0A → цикл: LDY $D9,X → LDA $EA,X → STY $EA,X → STA $D9,X.
; Выход: Буферы $D9-$EA и $EA-$FB поменяны местами (двойная буферизация).
; ============================================================================

LDC0D: LDX    #$0A    
LDC0F: LDY    $D9,X   
       LDA    $EA,X   
       STY    $EA,X   
       STA    $D9,X   
       DEX            
       BPL    LDC0F   
       RTS            

; ============================================================================
; LDC1B — ПРОВЕРКА КОЛЛИЗИЙ (пуля vs объект)
; Назначение: проверка попадания пули в объект (по Y-координатам).
; Вход:  $86 (флаг), $88 (Y-объекта), $D6 (Y-пули), $80 (индекс).
; Действие: BIT $86 → BPL LDC69 (если флаг не установлен → выход).
;           CMP $88 → BEQ LDC36 (если Y совпадают → попадание).
;           ADC #$0F → CMP $88 → BCC LDC69 (если разница > 15 → промах).
; Выход: если попадание — переход на LDC3F (обработка).
; ============================================================================
LDC1B: BIT    $86     
       BPL    LDC69   
       CMP    $88     
       BEQ    LDC36   
       BCS    LDC69   
       ADC    #$0F    
       CMP    $88     
       BCC    LDC69   
       LDA    $D6     
       LDX    $80     
       CMP    LDD63,X 
       BCS    LDC69   
       BCC    LDC3F   
LDC36: LDA    $D6     
       LDX    $80     
       CMP    LDD63,X 
       BCS    LDC6B   
LDC3F: LDA    $AD     
       BMI    LDC69   
       LDA    #$04    
       STA    $E8     
       LDA    $AA     
       BPL    LDC51   
       LDA    #$00    
       STA    $CD     
       STA    $CC     
LDC51: LDA    $E4     
       ORA    #$80    
       STA    $E4     
; ============================================================================
; LDC57 — СБРОС СОСТОЯНИЯ (Game Over / коллизия)
; Назначение: очистка переменных после столкновения или Game Over.
; Вход:  нет (вызывается при коллизии).
; Действие: LDA #$00 → STA $E5 (анимация), $E6 (враг), $E7 (таймер), $E9 (звук).
;           STA AUDV1 (тишина).
;           LDA $C8 → ORA #$80 → STA $C8 (флаг сброса).
; Выход: Все переменные сброшены, звук выключен.
; ============================================================================
LDC57: LDA    #$00    
       STA    $E5     
       STA    $E6     
       STA    $E7     
       STA    $E9     
       STA    AUDV1   
       LDA    $C8     
       ORA    #$80    
       STA    $C8     
LDC69: LDA    #$80    
LDC6B: RTS            

; ============================================================================
; LDC6C — ИНИЦИАЛИЗАЦИЯ ЗВУКА КАНАЛА 1
; Назначение: загрузка начальных значений для второго канала.
; Вход:  нет.
; Действие: LDX #$04 → цикл LDA LDD2E,X → STA $F0,X (X=4..0).
;           INX → STX $EF (индекс = 0).
; Выход: $F0-$F4 заполнены из LDD2E, $EF = 0.
; ============================================================================
LDC6C: LDX    #$04    
LDC6E: LDA    LDD2E,X 
       STA    $F0,X   
       DEX            
       BPL    LDC6E   
       INX            
       STX    $EF     
       RTS            

; ============================================================================
; LDC7A — ПРОВЕРКА ПОПАДАНИЯ (hit check)
; Назначение: проверка попадания пули в объект по X/Y.
; Вход:  A (X-пули), $87 (X-объекта), $CD (таймер), $80 (индекс).
; Действие: CMP $87 → BEQ LDC86 (если X совпадают → попадание).
;           BCS LDC9E (если X пули > X объекта → промах).
;           ADC #$04 → CMP $87 → BCC LDC9E (если разница > 4 → промах).
;           LDA $CD → CLC → ADC #$01 → ASL → CMP LDD63,X.
; Выход: A = 1 (промах) или 0 (попадание).
; ============================================================================
LDC7A: CMP    $87     
       BEQ    LDC86   
       BCS    LDC9E   
       ADC    #$04    
       CMP    $87     
       BCC    LDC9E   
LDC86: LDX    $80     
       LDA    $CD     
       CLC            
       ADC    #$01    
       ASL            
       CMP    LDD63,X 
       BCS    LDC9E   
       LDA    $87     
       STA    $D3     
       LDA    #$00    
       STA    $CC     
       STA    $CD     
       RTS            

LDC9E: LDA    #$01    
       RTS            


; ============================================================================
; LDCA1 — INIT AUDIO (инициализация звука)
; Вход:  нет.
; Действие: LDA #$00 → STA $EA/$EB (каналы), $D9/$DA (длительности).
;           LDX #$03 → STX $EC (громкость), INX → STX $DB (тип сигнала).
; Выход: Аудио-переменные сброшены для нового звука.
; ============================================================================

LDCA1: LDA    #$00    
       STA    $EA     
       STA    $EB     
       STA    $D9     
       STA    $DA     
       LDX    #$03    
       STX    $EC     
       INX            
       STX    $DB     
       RTS            

; ============================================================================
; LDCB3 — УСТАНОВКА ТАЙМЕРА ЗВУКА
; Назначение: обновление таймера для звуковых эффектов.
; Вход:  A = новое значение таймера, $E6 (текущий таймер).
; Действие: CMP $E6 → BCC LDCBD (если A < текущего → выход).
;           STA $E6 (обновить таймер) → LDA #$00 → STA $E7 (сброс счётчика).
; Выход: $E6/$E7 обновлены (таймер звука).
; ============================================================================
LDCB3: CMP    $E6     
       BCC    LDCBD   
       STA    $E6     
       LDA    #$00    
       STA    $E7     
LDCBD: RTS            

; ============================================================================
; LDCBE — ОЧИСТКА БУФЕРА СЧЁТА
; Назначение: обнуление буфера для отрисовки счёта (6 цифр).
; Вход:  нет.
; Действие: LDX #$05 (6 итераций) → LDY #$03 → цикл STY $FA,X.
;           Заполняет $FA-$FF значением $03 (пустая цифра).
; Выход: Буфер $FA-$FF = $03 (все цифры пустые).
; ============================================================================
LDCBE: LDX    #$05    
       LDY    #$03    
LDCC2: STY    $FA,X   
       DEX            
       BPL    LDCC2   
       RTS            


; ============================================================================
; LDCC8 — CLEAR AUDIO BUFFER (очистка аудио-буфера)
; Вход:  нет.
; Действие: LDY #$00, LDX #$0F → цикл STY $C9,X (очистка $C9-$D8).
;           LDX #$08 → STX $E4 (счётчик сегментов = 8).
; Выход: Буфер $C9-$D8 очищен, $E4 = 8.
; ============================================================================

LDCC8: LDY    #$00    
       LDX    #$0F    
LDCCC: STY    $C9,X   
       DEX            
       BPL    LDCCC   
       LDX    #$08    
       STX    $E4     
       RTS            

LDCD6: .byte $20,$8A,$20,$0E,$20,$8F
LDCDC: .byte $DA,$D8,$DA,$D8,$DA,$D9
LDCE2: .byte $97,$CC,$09
LDCE5: .byte $DE,$DE,$DF
LDCE8: .byte $00,$01,$01,$01
LDCEC: .byte $00,$00,$00,$00,$00,$00,$00,$00,$03,$01,$01,$01,$01,$01,$01,$01
; === $DD00: КАРТА УРОВНЯ (26 байт, $DD00-$DD19). ===
;     Типы сегментов: 00 = пусто, 01 = камень, 02 = кратер,
;     03 = мина, 08 = танк/машина.
;     ВАЖНО: карта начинается с 5-го байта строки ниже ($DD00).
;     Первые 4 байта ($DCFC-$DCFF) — хвост таблицы масок LDCEC.
;     Далее (LDD03, LDD05, ...) — фрагменты этой же карты,
;     размеченные Distella по прямым ссылкам из кода. ===
       .byte $01,$01,$01,$01,$01,$01,$01
LDD03: .byte $01,$01
; === ТАБЛИЦА СМЕЩЕНИЙ (4 байта: 02, 01, 00, 00) ===
LDD05: .byte $02,$01,$00,$00
; === ТАБЛИЦА МАСОК (5 байт) ===
LDD09: .byte $00,$00,$00,$08,$00
; === ТАБЛИЦА МАСОК (8 байт) ===
LDD0E: .byte $08,$00,$08,$00,$08,$08,$00,$08
; === ТАБЛИЦА (2 байта: 03, 02) ===
LDD16: .byte $03,$02
; === ТАБЛИЦА (2 байта: 02, 01) ===
LDD18: .byte $02,$01
; === ТАБЛИЦА X-СМЕЩЕНИЙ (17 байт) ===
LDD1A: .byte $01,$FF,$FF,$FE,$FE,$FD,$80,$20,$40,$10,$08,$02,$04,$01,$80,$20
       .byte $40
; === ТАБЛИЦА (3 байта: 10, 20, 40) ===
LDD2B: .byte $10,$20,$40
; === ТАБЛИЦА НАЧАЛЬНЫХ ЗНАЧЕНИЙ (5 байт: 1A, 1E, 12, 19, 00) ===
LDD2E: .byte $1A,$1E,$12,$19,$00
; === ТАБЛИЦА (6 байт: 55, 55, 60, 60, 65, 70) ===
LDD33: .byte $55,$55,$60,$60,$65,$70
; === ТАБЛИЦА (5 байт: 14, 28, 3C, 50, 68) ===
LDD39: .byte $14,$28,$3C,$50,$68
; === ТАБЛИЦА (14 байт) ===
LDD3E: .byte $0A,$84,$00,$02,$01,$03,$04,$06,$05,$07,$08,$0A,$09,$0B
; === ТАБЛИЦА (12 байт: 0E, 03, 15, 08, 2A, 1C, 32, 24, 46, 38, 4B, 3F) ===
LDD4C: .byte $0E,$03,$15,$08,$2A,$1C,$32,$24,$46,$38,$4B,$3F
; === ТАБЛИЦА (7 байт: 01, 02, 02, 03, 02, 02, 03) ===
LDD58: .byte $01,$02,$02,$03,$02,$02,$03
; === ТАБЛИЦА БОНУСОВ/СКОРОСТЕЙ (4 байта: 01, 01, 02, FD) ===
LDD5F: .byte $01,$01,$02,$FD
; === ТАБЛИЦА (4 байта: 06, 01, 01, 07) ===
LDD63: .byte $06,$01,$01,$07
; === ТАБЛИЦА (5 байт: 80, 00, 00, 00, 50) ===
LDD67: .byte $80,$00,$00,$00,$50
; === ТАБЛИЦА (2 байта: 50, 90) ===
LDD6C: .byte $50,$90
; === ТАБЛИЦА (1 байт: 05) ===
LDD6E: .byte $05
; === ТАБЛИЦА (3 байта: 10, 08, 08) ===
LDD6F: .byte $10,$08,$08
; === ТАБЛИЦА (10 байт: 00, 14, 28, 14, 00, 02, 01, 01, 00, 04) ===
LDD72: .byte $00,$14,$28,$14,$00,$02,$01,$01,$00,$04
; === ТАБЛИЦА (8 байт: 70, 00, 00, 02, 04, FF, 00, 08) ===
LDD7C: .byte $70,$00,$00,$02,$04,$FF,$00,$08
; === ТАБЛИЦА (42 байта: 00, 01, 01, 01, 00, 00, 00, 04, 08, 07, ...) ===
LDD84: .byte $00,$01,$01,$01,$00,$00,$00,$04,$08,$07,$0D,$13,$1B,$23,$29,$2F
       .byte $37,$3F,$45,$4B,$51,$80,$40,$20,$10,$08,$04,$02,$01,$80,$40,$20
       .byte $10,$08
; === ТАБЛИЦА (3 байта: 04, 02, 01) ===
LDDA6: .byte $04,$02,$01
; === ТАБЛИЦА (1 байт: FF) ===
LDDA9: .byte $FF
; === ТАБЛИЦА (7 байт: 00, 01, 05, 01, 03, 02, 06) ===
LDDAA: .byte $00,$01,$05,$01,$03,$02,$06
; === ТАБЛИЦА (2 байта: 44, 40) ===
LDDB1: .byte $44,$40
; === ТАБЛИЦА ИНИЦИАЛИЗАЦИИ (17 байт, копируется в $AE-$C0) ===
LDDB3: .byte $04,$30,$00,$00,$7D,$00,$00,$FF,$01,$C0,$FF,$03,$E0,$FF,$87,$F0
       .byte $FF,$EF
; === ТАБЛИЦА ОТРИСОВКИ (большая, до LDE5F) ===
LDDC5: .byte $02,$04,$06,$20,$20,$00,$24,$00,$00,$82,$20,$05,$20,$00,$86,$00
       .byte $04,$03,$06,$20,$00,$20,$00,$85,$20,$20,$00,$86,$06,$05,$00,$0B
       .byte $0B,$0A,$0B,$0B,$09,$0A,$0B,$20,$20,$20,$20,$00,$80,$00,$05,$07
       .byte $07,$20,$02,$20,$02,$07,$20,$20,$00,$20,$00,$80,$00,$06,$03,$17
       .byte $16,$14,$22,$26,$82,$24,$20,$00,$20,$20,$00,$20,$86,$06,$00,$20
       .byte $00,$C0,$40,$40,$03,$15,$16,$17,$14,$16,$20,$83,$01,$00,$20,$80
       .byte $07,$06,$20,$26,$20,$86,$21,$22,$01,$20,$20,$86,$00,$05,$07,$20
       .byte $20,$00,$8B,$0B,$0A,$09,$0B,$20,$20,$84,$06,$00,$20,$00,$C0,$43
       .byte $40,$02,$05,$02,$17,$15,$22,$24,$82,$02,$00,$20,$20,$09,$0B,$8F
       .byte $20,$20,$04,$85,$02,$07,$20,$20,$86,$12,$15
; === ТАБЛИЦА ОТРИСОВКИ (продолжение, до LDE8F) ===
LDE60: .byte $16,$40,$08,$40,$60,$02,$48,$10,$03,$0C,$10,$60,$03,$60,$48,$80
       .byte $48,$0C,$03,$03,$02,$10,$60,$10,$03,$03,$6C,$6C,$43,$03,$08,$08
       .byte $6C,$0C,$03,$40,$80,$00,$0B,$08,$6C,$60,$03,$48,$48,$88,$40,$63
; === ТАБЛИЦА ОТРИСОВКИ (продолжение, до LDF34) ===
LDE90: .byte $68,$02,$06,$06,$02,$02,$06,$00,$58,$70,$30,$34,$60,$9C,$9C,$99
       .byte $70,$10,$38,$80,$18,$18,$70,$79,$0C,$7B,$7B,$00,$0A,$5E,$54,$1C
       .byte $49,$60,$00,$0A,$31,$4A,$98,$0E,$61,$89,$1C,$98,$4B,$4B,$93,$01
       .byte $44,$06,$02,$51,$03,$06,$04,$6B,$54,$4C,$0A,$54,$50,$18,$00,$78
       .byte $40,$60,$40,$48,$00,$00,$0C,$58,$90,$98,$1C,$60,$68,$80,$30,$08
       .byte $10,$00,$00,$08,$10,$30,$04,$4C,$94,$60,$69,$04,$38,$5C,$14,$3C
       .byte $00,$54,$31,$71,$89,$61,$2C,$06,$49,$62,$04,$00,$04,$31,$0C,$54
       .byte $11,$48,$90,$01,$18,$24,$98,$00,$40,$49,$90,$00,$88,$4C,$50,$50
       .byte $89,$00,$28,$31,$14,$10,$10,$38,$50,$00,$00,$09,$08,$14,$64,$70
       .byte $72,$98,$98,$98,$04,$04,$5C,$4C,$99,$04,$48,$48,$98,$48,$58,$48
       .byte $68,$81,$71,$09,$34

; ============================================================================
; LDF35 — ТАБЛИЦА ГРОМКОСТИ (AUDV1) для второго канала
; Размер: 46 байт
; Значения: 07, 07, 07... 08, 08... (огибающая затухания).
; ============================================================================

; === ТАБЛИЦА ГРОМКОСТИ (AUDV1, 46 байт) ===
LDF35: .byte $07,$07,$07,$07,$07,$07,$07,$07,$08,$08,$07,$06,$05,$04,$03,$02
       .byte $08,$08,$08,$05,$05,$05,$0B,$0A,$08,$07,$05,$04,$03,$01,$0A,$09
       .byte $08,$07,$06,$05,$04,$03,$03,$04,$05,$06,$07,$08,$09,$0A
; === ТАБЛИЦА (5 байт: 04, 08, 08, 06, 08) ===
LDF63: .byte $04,$08,$08,$06,$08
; === ТАБЛИЦА (5 байт: 10, 00, 08, 10, 16) ===
LDF68: .byte $10,$00,$08,$10,$16

; ============================================================================
; LDF6D — ТАБЛИЦА ТИПОВ СИГНАЛА (AUDC1) для второго канала
; Размер: 5 байт (1E, 04, 04, 04, 0F)
; 1E = шум (взрыв), 04 = чистый тон (выстрел), 0F = искажение.
; ============================================================================

; === ТАБЛИЦА ТИПОВ (AUDC1, 5 байт: 1E, 04, 04, 04, 0F) ===
LDF6D: .byte $1E,$04,$04,$04,$0F
; === ТАБЛИЦА (6 байт: 04, 00, 01, 01, 01, 01) ===
LDF72: .byte $04,$00,$01,$01,$01,$01

; ============================================================================
; LDF78 — ТАБЛИЦА ЧАСТОТ (AUDF1) для второго канала
; Размер: 46 байт
; Значения: 0E, 0D, 0C... 17, 18, 19... (свип частоты).
; ============================================================================

; === ТАБЛИЦА ЧАСТОТ (AUDF1, 46 байт) ===
LDF78: .byte $0E,$0D,$0C,$0B,$0A,$09,$08,$07,$17,$18,$19,$1A,$1B,$1C,$1D,$1E
       .byte $11,$14,$18,$11,$14,$18,$07,$06,$07,$06,$07,$06,$07,$06,$0F,$10
       .byte $11,$12,$13,$14,$15,$16,$16,$15,$14,$13,$12,$11,$10,$0F

; ============================================================================
; LDFA6 — ТАБЛИЦА ЧАСТОТ ДЛЯ ЗВУКА МОТОРА (AUDF0)
; Размер: 63 байта
; Значения: 14, 14, 14, 14, 1F, 1F, 1F, 0B, 0B... (вибрация двигателя).
; ============================================================================

; === ТАБЛИЦА ЧАСТОТ МОТОРА (AUDF0, 63 байта) ===
LDFA6: .byte $14,$14,$14,$14,$1F,$1F,$1F,$0B,$0B,$0B,$0D,$0D,$0B,$0B,$1F,$1F
       .byte $0F,$0F,$0F,$0F,$07,$07,$07,$08,$08,$08,$1F,$1F,$08,$08,$07,$07
       .byte $14,$14,$14,$14,$10,$10,$10,$10,$0F,$0F,$0F,$0F,$0E,$0E,$0D,$0D
       .byte $0D,$0D,$06,$06,$06,$07,$07,$07,$1B,$1B,$07,$07,$06,$06
; === ТАБЛИЦА ЦВЕТОВ (28 байт) ===
LDFE4: .byte $00,$00,$00,$00,$10,$10,$00,$00,$2E,$10,$00,$20,$00,$20,$8D,$F9
       .byte $FF,$4C,$1F,$D0,$00,$00,$00,$00,$03,$D0,$00,$F0
