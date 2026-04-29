#ifndef ADCMANAGE_H
#define ADCMANAGE_H


#define RB_SIZE 16384

typedef enum {
    TRIG_AUTO = 0,
    TRIG_NORMAL,
    TRIG_SINGLE,
    TRIG_STOP
} TriggerMode;

typedef enum {
    EDGE_RISING = 0,
    EDGE_FALLING
} TriggerEdge;

typedef struct
{
    // ===== 触发相关 =====
    TriggerMode mode;      // AUTO / NORMAL / SINGLE / STOP
    TriggerEdge edge;      // 上升沿 / 下降沿
    uint8_t level;         // trigger level (0~255)

    // ===== 采样相关 =====
    uint32_t sample_ns;    // 采样周期（ns）

    // ===== 波形窗口 =====
    uint16_t frame_size;   // 一帧点数（2048）
    uint16_t pre;          // trigger前
    uint16_t post;         // trigger后

    // ===== 状态 =====
    uint8_t armed;         // 是否等待触发（NORMAL/SINGLE用）
    uint8_t triggered;     // 是否已经触发

} ScopeConfig;

void SetSampleRate(uint32_t fs);
uint8_t* getRingbuf(void);
void ADCProcess(void);

#endif
