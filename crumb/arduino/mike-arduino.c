//-- Pins for Shift Registers
#define SER 0
#define RCLK 1
#define SRCLK 2
#define _SRCLR 3

//-- Write Enable pin for EEPROM
#define WRITE 12

//-- Choice of EEPROM 1 or 2 for the CPU. Microcode instructions are 16 bit 
//-- and need to be split into 8 bits for each EEPROM
#define CHOICE 13

//-- EEPROM 1 Control signals

#define II 1 << 0
#define RO 1 << 1
#define RI 1 << 2
#define MI 1 << 3
#define OI 1 << 4
#define BI 1 << 5
#define EO 1 << 6
#define SU 1 << 7

//-- EEPROM 2 Control Signals

#define CO 1 << 8
#define CE 1 << 9
#define J 1 << 10
#define AO 1 << 11
#define AI 1 << 12
#define BO 1 << 13
#define IO 1 << 14
#define HLT 1 << 15

//-- 8 data pins to write 8bit data to the EEPROM f

int dataPins[] = {4, 5, 6, 7, 8, 9, 10, 11};

//-- Our instruction Microcode. We can use up to 16

uint16_t data[] = {
	CO|MI, CE|RO|II, 0, 0, 0, 0, 0, 0,  		// NOP - 0000
	CO|MI, CE|RO|II, IO|MI, RO|AI, 0, 0, 0, 0,   	// LDA - 0001
	CO|MI, CE|RO|II, IO|MI, RO|BI, EO|AI, 0, 0, 0,	// ADD - 0010	
	0, 0, 0, 0, 0, 0, 0, 0,    	
	0, 0, 0, 0, 0, 0, 0, 0,				
	0, 0, 0, 0, 0, 0, 0, 0, 
	0, 0, 0, 0, 0, 0, 0, 0,
	0, 0, 0, 0, 0, 0, 0, 0,
	0, 0, 0, 0, 0, 0, 0, 0, 
	0, 0, 0, 0, 0, 0, 0, 0, 
	0, 0, 0, 0, 0, 0, 0, 0, 
	0, 0, 0, 0, 0, 0, 0, 0, 
	0, 0, 0, 0, 0, 0, 0, 0, 
	CO|MI, CE|RO|II, IO|J, 0, 0, 0, 0, 0, 		// JMP - 1101
	CO|MI, CE|RO|II, AO|OI, 0, 0, 0, 0, 0,		// OUT - 1110 
	CO|MI, CE|RO|II, HLT, 0, 0, 0, 0, 0	  	// HLT - 1111
};

void setup() {

	//-- Setup for writing to EEPROM

	pinMode(SER, OUTPUT);
	pinMode(RCLK, OUTPUT);
	pinMode(SRCLK, OUTPUT);
	pinMode(_SRCLR, OUTPUT);
	digitalWrite(_SRCLR, HIGH);

	pinMode(WRITE, OUTPUT);
	digitalWrite(WRITE, HIGH);
	
	pinMode(CHOICE, INPUT);
	int choice = digitalRead(CHOICE);

	for(int i = 0; i < 8; i++){
		pinMode(dataPins[i], OUTPUT);
	}

	//-- Write Data to EEPROM

	for(int adr = 0; adr < sizeof(data)/sizeof(data[0]); adr++){

		//-- Load Address into the Register

		AddressShiftOut(SER, SRCLK, MSBFIRST, adr, 11);

		//-- Shift bits right 8 if writing to other EEPROM

		if(choice == 1)
			SetDataOut(data[adr] >> 8);
		else if(choice == 0)
			SetDataOut(data[adr]);
	}		
}

//-- Function to write address to the shift registers

void AddressShiftOut(int dataPin, int clockPin, int bitOrder, int val, int bits)
{

    for (int i = 0; i < bits; i++) {
        if (bitOrder == LSBFIRST)
            digitalWrite(dataPin, !!(val & (1 << i)));
        else
            digitalWrite(dataPin, !!(val & (1 << (bits - 1 - i))));

        delay(1);
        digitalWrite(clockPin, HIGH);
        delay(1);
        digitalWrite(clockPin, LOW);
        delay(1);
    }
}

// Write data to the EEPROM

void SetDataOut(int val){

	for(int i = 0; i < 8; i++){
		digitalWrite(dataPins[i], bitRead(val, i));
	}
	delay(1);
	digitalWrite(WRITE, LOW);
	delay(1);
	digitalWrite(WRITE, HIGH);
}

// The loop function runs over and over again forever

void loop() {



}