# handleRoomBinaryMessageReceived函数执行流程图

```mermaid
flowchart TD
    A[handleRoomBinaryMessageReceived函数开始] --> B{接收消息事件对象}
    B --> C[包含userId和message(ArrayBuffer)]
    C --> D[控制台输出消息日志]
    D --> E[调用parser函数处理消息]
    E --> F[tlv2String解析ArrayBuffer]
    F --> G{解析出type和value}
    G --> H{根据type查找处理函数}
    H --> I[type为BRIEF]
    I --> J[处理状态变化信息]
    J --> K{判断状态码}
    K --> L[THINKING: 设置AI思考状态]
    K --> M[SPEAKING: 设置AI说话状态]
    K --> N[FINISHED: 取消AI说话状态]
    K --> O[INTERRUPTED: 设置打断消息]
    
    H --> P[type为SUBTITLE]
    P --> Q[处理字幕信息]
    Q --> R[解析字幕数据]
    R --> S{检查音频是否启用}
    S --> T[是: 添加到历史消息]
    S --> U[否: 忽略消息]
    
    H --> V[type为FUNCTION_CALL]
    V --> W[处理函数调用]
    W --> X[解析函数调用信息]
    X --> Y[根据函数名返回预定义响应]
    Y --> Z[通过sendUserBinaryMessage发送响应]
    
    L --> Z1[处理完成]
    M --> Z1
    N --> Z1
    O --> Z1
    T --> Z1
    U --> Z1
    Z --> Z1
    
    Z1[函数执行结束]
```
