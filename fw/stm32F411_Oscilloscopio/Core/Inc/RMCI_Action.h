#ifndef __RMCI_ACTION_H__
#define __RMCI_ACTION_H__



void RMCI_Action( void );

typedef struct CmdNode
{
    uint8_t Code;
    void (*Ptr)(void);
}cmdnode;

#endif



/* End of File */

