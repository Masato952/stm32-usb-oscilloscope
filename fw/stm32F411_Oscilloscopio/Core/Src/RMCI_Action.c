/*******************************************************************************

----------------- File Information ---------------------------------------------
       File Name: RMCI_Action.c
          Author: Zhang
     Discription: protocol RMCI parser
         Version: V1.00
Last Modify Date: 04/13/2026

*******************************************************************************/

#include "includes.h"


void RSP_SetTrigerMode(void)
{
//	SetTT(U8_RMCIData[0]);
}

void RSP_SetTrigerLevel(void)
{
//	SetTriggerLevel(U8_RMCIData[0]);
}

void RSP_SetPreTriger(void)
{

}

void RSP_SetSamplingRate(void)
{
	uint32_t period =
	    ((uint32_t)U8_RMCIData[0] << 24) |
	    ((uint32_t)U8_RMCIData[1] << 16) |
	    ((uint32_t)U8_RMCIData[2] << 8)  |
	    ((uint32_t)U8_RMCIData[3]);
	SetSampleRate(period);
}

cmdnode RMCI_CmdTable[] = {
{SET_TRIG_MODE,	RSP_SetTrigerMode},	//0x2A
{SET_TRIG_LEVL,	RSP_SetTrigerLevel},//0x2B
{SET_PRE_TRIG,	RSP_SetPreTriger},	//0x2C
{SET_SAMPlING_RATE,	RSP_SetSamplingRate}	//0x2D
};





void RMCI_Action( void )
{
	cmdnode const * tptr;
	void (*fptr)(void);
	uint8_t i, size;

	/* Search command set */
    tptr = RMCI_CmdTable ;
	size = sizeof(RMCI_CmdTable) / sizeof(cmdnode);
	for ( i = 0; i < size; i++ ) {
		if ( U8_RMCICmd == (tptr+i)->Code )
			break;
	}
	if ( i < size ) {
		fptr = (tptr+i)->Ptr;
		fptr();
	}

}










/* End of File */





