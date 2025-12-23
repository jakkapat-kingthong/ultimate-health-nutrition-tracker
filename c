/* --- PROTOTYPES --- */
void Init_Hardware(void);                  // ฟังก์ชันสำหรับตั้งค่าฮาร์ดแวร์ทั้งหมด (Clock, GPIO, FTM, SysTick)
void Shift_Byte(uint8_t data);             // ส่งข้อมูล 8 บิตเข้า Shift Register 74HC595 เพื่อขับ 7-Segment
void Update_Number(uint32_t val);          // แปลงตัวเลข (0–9999) เป็นหลักพัน/ร้อย/สิบ/หน่วย ใส่ลง display_buf[]
void Update_Win_Text(void);                // ตั้งค่า display_buf[] ให้แสดงคำว่า "Win"
void Update_Foul(void);                    // ตั้งค่า display_buf[] ให้แสดงคำว่า "Foul"
void SysTick_Handler(void);                // Interrupt Service Routine ของ SysTick (เรียกทุก 1 ms)
void Play_Short_Tone(void);                // (ประกาศไว้เฉย ๆ ยังไม่ได้ใช้) สำหรับเสียงสั้น ๆ
void Play_Countdown_Beep(void);            // เล่นเสียงบี๊บสั้น ๆ ตอนนับถอยหลัง 3-2-1
void Play_Whistle(void);                   // เริ่มเล่นเสียงนกหวีดตอน GO
void Set_Buzzer_Pitch(uint16_t mod_val);   // ตั้งค่า FTM0->MOD และ Duty ให้ได้ความถี่เสียงตามต้องการ
uint32_t Get_Random_Wait_Time(void);       // คืนค่าเวลาสุ่ม (ยังไม่ได้ใช้จริงใน state machine)


/* --- MAIN --- */
int main(void) {                           // จุดเริ่มต้นหลักของโปรแกรม
    uint32_t start_time = 0;               // เวลาเริ่มจับ Reaction (ms) ตอนเข้า state GAME
    uint32_t last_btn_time = 0;            // ใช้กันเด้งเวลาอ่านปุ่ม Reset (debounce: เว้นระยะกด)

    uint32_t btn1_press_time = 0;          // เวลาเริ่มกดปุ่มผู้เล่น 1 (ใช้ debounce 10 ms)
    uint32_t btn2_press_time = 0;          // เวลาเริ่มกดปุ่มผู้เล่น 2
    uint32_t current_time_diff = 0;        // ตัวแปรช่วยสำหรับเก็บเวลาต่างๆ (เช่นเวลาผ่านใน COUNTDOWN)
    uint32_t whistle_dt = 0;               // เวลาที่ผ่านไปตั้งแต่เริ่มเล่นเสียง Whistle (ใช้หยุดเสียง)

    Init_Hardware();                       // เรียกฟังก์ชันตั้งค่าฮาร์ดแวร์ทั้งหมดก่อนเริ่ม loop

    while(1) {                             // วนลูปตลอด (โปรแกรมฝังตัวไม่มีการ return)
        rng_seed++;                        // เพิ่มค่า seed ทีละ 1 ทุก loop เพื่อใช้สุ่มเวลา (ถ้าเรียกใช้ภายหลัง)

        /* --- TONE CONTROL --- */
        if (is_whistle) {                                                     // ถ้าตอนนี้กำลังเล่นเสียงนกหวีดอยู่
            whistle_dt = ms_counter - whistle_start_time;                     // คำนวณเวลาที่เล่นไปแล้ว (ms)
            if (whistle_dt > 250) {                                           // ถ้าเล่นเกิน 250 ms แล้ว
                 BUZZER_PWM_OFF;                                              //   ปิด PWM (หยุดเสียง)
                 is_whistle = 0;                                              //   เคลียร์ flag ว่าไม่เล่น whistle แล้ว
                 Set_Buzzer_Pitch(DEFAULT_MOD);                               //   คืนค่า MOD ของ FTM0 กลับค่าปกติ
            } else {                                                          // ถ้ายังไม่ครบ 250 ms
                if ((whistle_dt / 8) % 2 == 0) Set_Buzzer_Pitch(70);          //   ช่วงคู่: ตั้ง pitch = MOD 70 (เสียงสูงกว่า)
                else Set_Buzzer_Pitch(85);                                    //   ช่วงคี่: ตั้ง pitch = MOD 85 (เสียงต่ำกว่า)
                BUZZER_PWM_ON;                                                //   เปิด PWM ให้มีเสียงออก
            }
        }
        else if (is_melody) {                                                 // ถ้าไม่ได้เล่น whistle แต่กำลังเล่น melody (เพลงชนะ)
            if (ms_counter - melody_timer > current_note_duration) {          //   ถ้าเวลาที่ผ่านเกินระยะเวลาของโน้ตปัจจุบัน
                melody_timer = ms_counter;                                    //   รีเซ็ตเวลาเริ่มของโน้ตใหม่เป็นตอนนี้
                melody_step++;                                                //   ขยับไปโน้ตลำดับถัดไป (step +1)

                if (is_super_win) {                                           //   ถ้าเป็นกรณี Super Win
                    /* VICTORY FANFARE */
                    switch(melody_step) {                                     //   เลือกการกระทำตามโน้ตตัวที่เท่าไหร่
                        case 1: Set_Buzzer_Pitch(NOTE_C5); BUZZER_PWM_ON; current_note_duration = 80;  break; // C5 80ms
                        case 2: Set_Buzzer_Pitch(NOTE_E5); BUZZER_PWM_ON; current_note_duration = 80;  break; // E5 80ms
                        case 3: Set_Buzzer_Pitch(NOTE_G5); BUZZER_PWM_ON; current_note_duration = 80;  break; // G5 80ms
                        case 4: BUZZER_PWM_OFF;                           current_note_duration = 20;  break; // เว้นวรรค 20ms
                        case 5: Set_Buzzer_Pitch(NOTE_E5); BUZZER_PWM_ON; current_note_duration = 80;  break;
                        case 6: Set_Buzzer_Pitch(NOTE_G5); BUZZER_PWM_ON; current_note_duration = 80;  break;
                        case 7: Set_Buzzer_Pitch(NOTE_C6); BUZZER_PWM_ON; current_note_duration = 80;  break;
                        case 8: BUZZER_PWM_OFF;                           current_note_duration = 20;  break;
                        case 9:  Set_Buzzer_Pitch(NOTE_C6); BUZZER_PWM_ON; current_note_duration = 100; break;
                        case 10: Set_Buzzer_Pitch(NOTE_E6); BUZZER_PWM_ON; current_note_duration = 100; break;
                        case 11: Set_Buzzer_Pitch(NOTE_G6); BUZZER_PWM_ON; current_note_duration = 400; break; // โน้ตสุดท้ายยาว
                        case 12: BUZZER_PWM_OFF; is_melody = 0; Set_Buzzer_Pitch(DEFAULT_MOD); break;         // จบเพลง, ปิดเสียง
                    }
                } else {                                                      //   ถ้าเป็นกรณี Win ปกติ (ไม่ใช่ Super Win)
                    /* NORMAL WIN */
                    switch(melody_step) {                                     //   เพลงสั้น ๆ แค่ 2 โน้ต
                        case 1: Set_Buzzer_Pitch(NOTE_E5); BUZZER_PWM_ON; current_note_duration = 150; break;
                        case 2: Set_Buzzer_Pitch(NOTE_C6); BUZZER_PWM_ON; current_note_duration = 300; break;
                        case 3: BUZZER_PWM_OFF; is_melody = 0; Set_Buzzer_Pitch(DEFAULT_MOD); break;         // จบเพลง ปิดเสียง
                    }
                }
            }
        }
        else {                                                                // ถ้าไม่ได้เล่น Whistle และไม่ได้เล่น Melody
            if (is_short_tone && ((ms_counter - short_tone_trig_time) > 40)) {//   ถ้ามีเสียง beep สั้น และเกิน 40 ms แล้ว
                 BUZZER_PWM_OFF;                                              //     ปิดเสียง
                 is_short_tone = 0;                                           //     เคลียร์ flag ว่าไม่มี short tone แล้ว
                 Set_Buzzer_Pitch(DEFAULT_MOD);                               //     คืนค่า MOD ให้ค่า default
            }
            if (is_buzzing && ((ms_counter - buzzer_trig_time) > 500)) {      //   ถ้ามีเสียงยาว (เช่นฟาวล์) และเล่นเกิน 500 ms
                BUZZER_PWM_OFF;                                               //     ปิดเสียง
                is_buzzing = 0;                                               //     เคลียร์ flag
            }
        }

        /* --- Input Handling --- */
        if (state != END) {                                                   // ถ้ายังไม่อยู่ใน state END (ยังเล่นเกมอยู่)
            uint8_t current_winner = 0;                                       // ตัวแปรภายใน loop นี้สำหรับเก็บว่าใครชนะ/ฟาวล์

            if (BTN1_RAW) {                                                   // ถ้าปุ่มผู้เล่น 1 กำลังกด (Active Low → อ่านกลับด้าน)
                if (btn1_press_time == 0) btn1_press_time = ms_counter;       // ถ้าเพิ่งเริ่มกดครั้งแรก → จดเวลาเริ่มกด
                if ((ms_counter - btn1_press_time) >= 10) {                   // ถ้ากดค้างนานเกิน 10 ms → ผ่าน debounce
                    if (state == COUNTDOWN || state == SHOW_GO) {             //   ถ้ายังอยู่ในช่วง COUNTDOWN หรือ GO
                        current_winner = 3;                                   //   ถือว่าเป็น False Start (ฟาวล์) → ใช้ code = 3
                    } 
                    else if (state == GAME) {                                 //   ถ้าอยู่ในช่วง GAME แล้ว (หลังไฟดับ)
                        current_winner = 1;                                   //   ผู้เล่น 1 เป็นคนชนะ (กดก่อน)
                    } 
                }
            } else { btn1_press_time = 0; }                                   // ถ้าปล่อยปุ่ม → รีเซ็ตเวลาเริ่มกด (รอกดรอบใหม่)

            if (BTN2_RAW) {                                                   // ถ้าปุ่มผู้เล่น 2 กำลังกด
                if (btn2_press_time == 0) btn2_press_time = ms_counter;       // เพิ่งเริ่มกด → จดเวลาเริ่ม
                if ((ms_counter - btn2_press_time) >= 10) {                   // ถ้ากดค้างอย่างน้อย 10 ms
                    if (state == COUNTDOWN || state == SHOW_GO) {             //   กดก่อนเวลา GO → ฟาวล์เหมือนกัน
                        current_winner = 3; 
                    } 
                    else if (state == GAME) {                                 //   ถ้าอยู่ในช่วง GAME
                        current_winner = 2;                                   //   ผู้เล่น 2 เป็นผู้ชนะ
                    } 
                }
            } else { btn2_press_time = 0; }                                   // ถ้าปล่อยปุ่ม → รีเซ็ตเวลา

            if (current_winner != 0) winner = current_winner;                 // ถ้าในรอบนี้มีคนชนะ หรือฟาวล์ → อัปเดตตัวแปร winner
        }
