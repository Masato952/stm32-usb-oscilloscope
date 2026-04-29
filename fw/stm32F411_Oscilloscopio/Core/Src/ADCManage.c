
#include "includes.h"


uint8_t ring_buf[RB_SIZE];

#define FRAME_SIZE 8092

uint8_t txBuf[FRAME_SIZE + 5];

ScopeConfig scope = {
    .mode = TRIG_AUTO,
    .edge = EDGE_RISING,
    .level = 128,

    .sample_ns = 100000,   // 100us

    .frame_size = 2048,
    .pre = 400,
    .post = 1648,

    .armed = 1,
    .triggered = 0
};



void SetSampleRate(uint32_t fs)
{
    uint32_t psc = (96000000 / (fs * 192)) - 1;
    if(psc > 65535)
        psc = 65535;
    __HAL_TIM_DISABLE(&htim3);

    htim3.Instance->PSC = psc;
    htim3.Instance->ARR = 191;

    __HAL_TIM_SET_COUNTER(&htim3, 0);
    __HAL_TIM_ENABLE(&htim3);
}

void ADCProcess(void)
{
}

uint8_t* getRingbuf(void){
	return ring_buf;
}

static uint8_t checksum(uint8_t *data, uint16_t len)
{
    uint8_t sum = 0;
    for(int i = 0; i < len; i++)
        sum += data[i];
    return sum;
}

void sendFrame(uint8_t *data, uint16_t len)
{
    if(len > FRAME_SIZE) return;

    txBuf[0] = 0xAA;
    txBuf[1] = 0x55;

    txBuf[2] = (len >> 8) & 0xFF;
    txBuf[3] = (len) & 0xFF;

    memcpy(&txBuf[4], data, len);

    txBuf[4 + len] = checksum(txBuf, 4 + len);

    CDC_Transmit_FS(txBuf, len + 5);
}

void HAL_ADC_ConvHalfCpltCallback(ADC_HandleTypeDef *hadc)
{
    sendFrame(&ring_buf[0], FRAME_SIZE);
}

void HAL_ADC_ConvCpltCallback(ADC_HandleTypeDef *hadc)
{
    sendFrame(&ring_buf[FRAME_SIZE], FRAME_SIZE);
}
