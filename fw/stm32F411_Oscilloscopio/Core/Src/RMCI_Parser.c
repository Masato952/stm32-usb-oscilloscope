/*******************************************************************************

----------------- File Information ---------------------------------------------
       File Name: RMCI_Parser.c
          Author: Zhang
     Discription: protocol RMCI parser
         Version: V1.00
Last Modify Date: 04/13/2026

*******************************************************************************/

#include "includes.h"


enum RMCIPacketStates {
	RMCI_PS_SOP = 0,
	RMCI_PS_Length,
	RMCI_PS_Cmd,
	RMCI_PS_Data,
	RMCI_PS_EOP,
};

uint8_t U8_RMCIRCSPacketFlags;
uint8_t U8_RMCICmd;
uint8_t U8_RMCIData[MAX_RMCI_DATA_LENGTH];

static volatile uint8_t TempInput;
static uint8_t U8_RMCIStateNum = 0;
static uint8_t U8_RMCIDataIndex = 0;
static uint8_t U8_RMCIDataLen = 0;

static uint8_t RMCI_Check_SOP( void )
{
	if ( RMCI_SOP == TempInput ) {
		U8_RMCIDataIndex = 0;
		U8_RMCIDataLen = 0;
		U8_RMCIRCSPacketFlags = 0;
		U8_RMCICmd = 0;
		return RMCI_PS_Length;
	}
	else{
		U8_RMCIRCSPacketFlags &= ~PF_ACTION;
		return RMCI_PS_SOP;
	}
}



static uint8_t RMCI_Check_Length( void )
{
	if ( (TempInput >= LENGTH_BASE ) && ((TempInput - LENGTH_BASE) <= MAX_RMCI_DATA_LENGTH) /*&& ( RMCI_EOP != TempInput)*/ ) {
		U8_RMCIDataLen = TempInput - LENGTH_BASE;//4 == [ + cmd + length + ]
		return RMCI_PS_Cmd;
	}
	else if (RMCI_SOP == TempInput ) {
		return RMCI_PS_Length;
	}
	else{
		return RMCI_PS_SOP;
	}
}



static uint8_t RMCI_Check_Cmd( void )
{
	if ( TempInput >= 0x20 ) {
		U8_RMCICmd = TempInput;
		if ( U8_RMCIDataLen ) {
			return RMCI_PS_Data;
		}
		else {
			return RMCI_PS_EOP;
		}
	}
	else{
		return RMCI_PS_SOP;
	}
}


static uint8_t RMCI_Check_Data( void )
{
	U8_RMCIData[U8_RMCIDataIndex++] = TempInput;
   if ( U8_RMCIDataIndex < U8_RMCIDataLen ) {
		return RMCI_PS_Data;
   }

	return RMCI_PS_EOP;
}


static uint8_t RMCI_Check_EOP( void )
{
	return ( TempInput==RMCI_EOP ) ? 0xFF : 0;
}


static uint8_t (* const RMCIPacketStates[])(void)={	// must match with CommStateNum
	RMCI_Check_SOP,
	RMCI_Check_Length,
	RMCI_Check_Cmd,
	RMCI_Check_Data,
	RMCI_Check_EOP,
};


uint8_t RMCI_Parser( uint8_t byte )
{
	uint8_t pass;

   if ( U8_RMCIStateNum >= sizeof(RMCIPacketStates)/sizeof(RMCIPacketStates[0]) ) {
		U8_RMCIStateNum = RMCI_PS_SOP;
        return U8_RMCIRCSPacketFlags;
	}
	TempInput = byte;
//	CheckSum += byte;
	pass = RMCIPacketStates[U8_RMCIStateNum]();

	if ( pass == 0 ) {
		U8_RMCIRCSPacketFlags |= PF_ERROR;
		RMCI_ParserReset();
	}
	else if ( pass == 0xFF ) {			// parsed successfully
	 	U8_RMCIRCSPacketFlags |= PF_ACTION;
		RMCI_ParserReset();
	}
	else {									// more states for parsing
		U8_RMCIStateNum = pass;
	}

	return U8_RMCIRCSPacketFlags;
}


void RMCI_ParserReset( void )
{
	U8_RMCIStateNum = RMCI_PS_SOP;
}

