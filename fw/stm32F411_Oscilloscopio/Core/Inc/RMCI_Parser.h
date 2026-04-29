#ifndef __RMCI_PARSER_H__
#define __RMCI_PARSER_H__

// definition of PacketFlags
#define PF_INIT						(0x1 << 7)
//#define PF_ADDRESS_16				(0x1 << 6)			// 1:16 bits ; 2:8 bits
#define PF_ACTION						(0x1 << 5)				// 1:packet is good, 0:action is done
#define PF_BROADCAST					(0x1 << 4)
#define PF_ERROR						(0x1 << 2)
#define PF_RMCI_SOP_EOP				(0x1 << 1)
#define PF_REPEAT						(0x1 << 0)
//RAEMESH Module Command Interface

// definition of CommStatus
#define CS_SUCCESS					(0x1 << 7)
#define CS_ERR_CMD					(0x1 << 6)
#define CS_ERR_DATA					(0x1 << 5)
#define CS_ERR_BUSY					(0x1 << 4)
#define CS_PENDING					(0x1 << 3)
#define CS_AUTORAE					(0x1 << 0)

#define RMCI_SOP							0x5B  //	'['Start of the RCMI packet  //RAEWatch#0010
#define RMCI_EOP							0x5D	//	']'end of it  //RAEWatch#0010



#define SET_TRIG_MODE			0x2A
#define SET_TRIG_LEVL			0x2B
#define SET_PRE_TRIG			0x2C
#define SET_SAMPlING_RATE		0x2D




#define LENGTH_BASE					(0x20 + 4)	// data length value == Total length of packet + 0x20, include '['and ']'
#define MAX_RMCI_DATA_LENGTH		0x64 //0x0C  12 byte is too small



extern uint8_t U8_RMCIRCSPacketFlags;
extern uint8_t U8_RMCICmd;
extern uint8_t U8_RMCIData[MAX_RMCI_DATA_LENGTH];

unsigned char RMCI_Parser( unsigned char byte );
void RMCI_ParserReset( void );









#endif		//file end


