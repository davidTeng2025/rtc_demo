/**
 * Copyright 2025 Beijing Volcano Engine Technology Co., Ltd. All Rights Reserved.
 * SPDX-license-identifier: BSD-3-Clause
 */

const Koa = require('koa');
const uuid = require('uuid');
const bodyParser = require('koa-bodyparser');
const cors = require('koa2-cors');
const { Signer } = require('@volcengine/openapi');
const fetch = require('node-fetch');
const { wrapper, assert, readFiles, verifySignature } = require('./util');
const TokenManager = require('./token');
const Privileges = require('./token').privileges;

const Scenes = readFiles('./scenes', '.json');

const app = new Koa();

// app.use(async (ctx, next) => {
//   if (ctx.method === 'OPTIONS') {
//     ctx.status = 204;          // 无内容即可
//     return;
//   }
//   await next();
// });

app.use(cors({
  origin: '*'
  // allowMethods: ['GET', 'POST', 'OPTIONS'],
  // allowHeaders: ['Content-Type', 'Authorization', 'Accept'],
  // optionsSuccessStatus: 204,   // 对旧版浏览器的兼容
  // credentials: false,
}));

app.use(bodyParser());

// 添加getVoiceList接口处理
app.use(async (ctx, next) => {
  if (ctx.path === '/getVoiceList' && ctx.method === 'POST') {
    await wrapper({
      ctx,
      apiName: 'getVoiceList',
      logic: async () => {
        // 返回预设的两种音色数据
        const voiceList = [
          {
            voiceType: "zh_female_wanwanxiaohe_moon_bigtts",
            imgUrl: "https://mediaservice-fe.volccdn.com/obj/vcloud-fe/aigc/static/image/TEACHING_ASSISTANT.a9b7ab5c.png",
            name: "温柔女声"
          },
          {
            voiceType: "zh_male_yangguangqingnian_emo_v2_mars_bigtts",
            imgUrl: "https://mediaservice-fe.volccdn.com/obj/vcloud-fe/aigc/static/image/SCREEN_READER.d17a401c.png",
            name: "阳光青年"
          }
        ];
        
        return {
          voiceList
        };
      }
    });
    // 重要：处理完后直接返回，不继续执行后续中间件
    return;
  }
  // 如果不是getVoiceList接口，则继续执行后续中间件
  await next();
});

// 添加getChatStats接口处理
app.use(async (ctx, next) => {
  if (ctx.path === '/getChatStats' && ctx.method === 'POST') {
    await wrapper({
      ctx,
      apiName: 'getChatStats',
      logic: async () => {
        // 获取传入的JSON内容
        const jsonData = ctx.request.body;
        
        // 打印接收到的JSON内容
        console.log('Received chat stats data:', JSON.stringify(jsonData, null, 2));
        
        // 返回成功响应
        return {
          success: true,
          message: 'Chat stats data received and logged successfully'
        };
      }
    });
    // 重要：处理完后直接返回，不继续执行后续中间件
    return;
  }
  // 如果不是getChatStats接口，则继续执行后续中间件
  await next();
});

app.use(async ctx => {
  /**
   * @brief 代理 AIGC 的 OpenAPI 请求
   */
  await wrapper({
    ctx,
    apiName: 'proxy',
    containResponseMetadata: false,
    logic: async () => {
      
      const { Action, Version = '2024-12-01' } = ctx.query || {};
      assert(Action, 'Action 不能为空');
      assert(Version, 'Version 不能为空');

      const { SceneID, VoiceType } = ctx.request.body;

      assert(SceneID, 'SceneID 不能为空, SceneID 用于指定场景的 JSON');

      const JSONData = Scenes[SceneID];
      assert(JSONData, `${SceneID} 不存在, 请先在 Server/scenes 下定义该场景的 JSON.`);

      const { VoiceChat = {}, AccountConfig = {} } = JSONData;
      assert(AccountConfig.accessKeyId, 'AccountConfig.accessKeyId 不能为空');
      assert(AccountConfig.secretKey, 'AccountConfig.secretKey 不能为空');

      let body = {};
      switch(Action) {
        case 'StartVoiceChat':
          body = JSON.parse(JSON.stringify(VoiceChat));
          // 如果提供了VoiceType参数，则更新TTS配置中的voice_type
          if (VoiceType) {
            if (body.Config && body.Config.TTSConfig && body.Config.TTSConfig.ProviderParams) {
              body.Config.TTSConfig.ProviderParams.audio.voice_type = VoiceType;
            }
          }
          // // 使用uuid重置LLMConfig.UserId
          // try {
          //   if (body.Config && 
          //       body.Config.LLMConfig && 
          //       body.Config.LLMConfig.CozeBotConfig) {
          //     // 生成新的UUID作为UserId
          //     const newUserId = uuid.v4();
          //     console.log('Generating new UserId for LLMConfig:', newUserId);
          //     body.Config.LLMConfig.CozeBotConfig.UserId = newUserId;
          //   }
          // } catch (error) {
          //   console.error('Failed to reset LLMConfig.UserId:', error);
          // }
          break;
        case 'StopVoiceChat':
          const { AppId, RoomId, TaskId } = VoiceChat;
          assert(AppId, 'VoiceChat.AppId 不能为空');
          assert(RoomId, 'VoiceChat.RoomId 不能为空');
          assert(TaskId, 'VoiceChat.TaskId 不能为空');
          body = {
            AppId, RoomId, TaskId
          };
          break;
        default:
          break;
      }
      // console.log("body",body);
      /** 参考 https://github.com/volcengine/volc-sdk-nodejs 可获取更多 火山 TOP 网关 SDK 的使用方式 */
      const openApiRequestData = {
        region: 'cn-north-1',
        method: 'POST',
        params: {
          Action,
          Version,
        },
        headers: {
          Host: 'rtc.volcengineapi.com',
          'Content-type': 'application/json',
        },
        body,
      };
      const signer = new Signer(openApiRequestData, "rtc");
      signer.addAuthorization(AccountConfig);
      
      /** 参考 https://www.volcengine.com/docs/6348/69828 可获取更多 OpenAPI 的信息 */
      const result = await fetch(`https://rtc.volcengineapi.com?Action=${Action}&Version=${Version}`, {
        method: 'POST',
        headers: openApiRequestData.headers,
        body: JSON.stringify(body),
      });
      // console.log("result",result);
      return result.json();
    }
  });




//   wrapper({
//     ctx,
//     apiName: 'getScenes',
//     logic: () => {
//       const scenes = Object.keys(Scenes).map((scene) => {
       
//         const { SceneConfig, AccountConfig, RTCConfig = {}, VoiceChat } = Scenes[scene];
//         console.log('===========> 展示 SceneConfig',SceneConfig);
//         console.log('===========> 展示 RTCConfig',RTCConfig);
//         const { AppId, RoomId, UserId, AppKey, Token } = RTCConfig;
//         assert(AppId, `${scene} 场景的 RTCConfig.AppId 不能为空`);
//         // 原始代码==========================>
//         // if (AppId && (!Token || !UserId || !RoomId)) {
//         //   // console.log('自动生成 Token',RTCConfig);
//         //   // RTCConfig.RoomId = "ChatRoom03";
//         //   // RTCConfig.UserId = "ChatBot01";
//         //   RTCConfig.RoomId = VoiceChat.RoomId = uuid.v4();
//         //   console.log('自动生成 RoomId',uuid.v4());
//         //   // RTCConfig.RoomId = VoiceChat.RoomId = RoomId || uuid.v4();
//         //   RTCConfig.UserId = VoiceChat.AgentConfig.TargetUserId[0] = uuid.v4();
//         //   // RTCConfig.UserId = VoiceChat.AgentConfig.TargetUserId[0] = UserId || uuid.v4();

//         //   assert(AppKey, `自动生成 Token 时, ${scene} 场景的 AppKey 不可为空`);
//         //   const key = new TokenManager.AccessToken(AppId, AppKey, RTCConfig.RoomId, RTCConfig.UserId);
//         //   key.addPrivilege(Privileges.PrivSubscribeStream, 0);
//         //   key.addPrivilege(Privileges.PrivPublishStream, 0);
//         //   key.expireTime(Math.floor(new Date() / 1000) + (24 * 3600));
//         //   RTCConfig.Token = key.serialize();
//         // }
      

//         // 适配多人同时进入demo进行会话：修改后的代码==========================>
//         // console.log('自动生成 Token',RTCConfig);
//         // RTCConfig.RoomId = "ChatRoom03";
//         // RTCConfig.UserId = "ChatBot01";
//         if (AppId && (!Token || !UserId || !RoomId)) {
//           RTCConfig.RoomId = VoiceChat.RoomId = uuid.v4();
//           console.log('自动生成 RoomId',uuid.v4());
//           // RTCConfig.RoomId = VoiceChat.RoomId = RoomId || uuid.v4();
//           // RTCConfig.UserId = VoiceChat.AgentConfig.TargetUserId[0] = uuid.v4();
//           RTCConfig.UserId = VoiceChat.AgentConfig.TargetUserId[0] = uuid.v4();
//           // RTCConfig.UserId = VoiceChat.AgentConfig.TargetUserId[0] = UserId || uuid.v4();

//           assert(AppKey, `自动生成 Token 时, ${scene} 场景的 AppKey 不可为空`);
//           const key = new TokenManager.AccessToken(AppId, AppKey, RTCConfig.RoomId, RTCConfig.UserId);
//           key.addPrivilege(Privileges.PrivSubscribeStream, 0);
//           key.addPrivilege(Privileges.PrivPublishStream, 0);
//           key.expireTime(Math.floor(new Date() / 1000) + (24 * 3600));
//           RTCConfig.Token = key.serialize();
          
//           //（适配多人同时进入demo进行会话：修改后的代码）使用uuid生成新的sceneId
//           SceneConfig.id = uuid.v4();
//           // SceneConfig.id = scene;
//           SceneConfig.botName = VoiceChat?.AgentConfig?.UserId;
//           SceneConfig.isInterruptMode = VoiceChat?.Config?.InterruptMode === 0;
//           SceneConfig.isVision = VoiceChat?.Config?.LLMConfig?.VisionConfig?.Enable;
//           SceneConfig.isScreenMode = VoiceChat?.Config?.LLMConfig?.VisionConfig?.SnapshoutConfig?.StreamType === 1;
          
          
//           // delete RTCConfig.AppKey;

//           // （适配多人同时进入demo进行会话：修改后的代码）更新Scenes数据，添加新的sceneId
//           Scenes[SceneConfig.id] = {SceneConfig, AccountConfig, RTCConfig, VoiceChat};
//         }
//         console.log('展示 SceneConfig',SceneConfig);
//         console.log('展示 RTCConfig',RTCConfig);
        
//         return {
//           scene: SceneConfig || {},
//           rtc: RTCConfig,
//         };
//       });
//       return {
//         scenes,
//       };
//     }
//   });
// });




wrapper({
  ctx,
  apiName: 'getScenes',
  logic: async () => {
    // 获取前端传递的sceneid参数
    const { sceneid = '' } = ctx.request.body || {};
    console.log('接收到sceneid参数:', sceneid);
    
    if (sceneid === '') {
      // 如果sceneid为空，则使用Custom配置作为模板
      const templateScene = Scenes['Custom'];
      if (!templateScene) {
        throw new Error('Custom场景模板不存在');
      }
      
      // 深度复制模板配置
      const newSceneConfig = JSON.parse(JSON.stringify(templateScene.SceneConfig || {}));
      const newAccountConfig = JSON.parse(JSON.stringify(templateScene.AccountConfig || {}));
      const newRTCConfig = JSON.parse(JSON.stringify(templateScene.RTCConfig || {}));
      const newVoiceChat = JSON.parse(JSON.stringify(templateScene.VoiceChat || {}));
      
      // 生成新的sceneId
      const newSceneId = uuid.v4();
      console.log('生成新的sceneId:', newSceneId);
      
      // 初始化配置实例
      newRTCConfig.RoomId = newVoiceChat.RoomId = uuid.v4();
      newRTCConfig.UserId = newVoiceChat.AgentConfig.TargetUserId[0] = uuid.v4();
      // 使用uuid重置LLMConfig.UserId
      try {
        if (newVoiceChat.Config && 
            newVoiceChat.Config.LLMConfig && 
            newVoiceChat.Config.LLMConfig.CozeBotConfig) {
          // 生成新的UUID作为UserId
          const newLLMUserId = uuid.v4();
          console.log('生成新的UserId用于LLMConfig:', newLLMUserId);
          newVoiceChat.Config.LLMConfig.CozeBotConfig.UserId = newLLMUserId;
        }
      } catch (error) {
        console.error('重置LLMConfig.UserId失败:', error);
      }
      
      // 使用uuid重置AgentConfig.UserId
      try {
        if (newVoiceChat.AgentConfig) {
          // 生成新的UUID作为AgentConfig.UserId
          const newAgentUserId = uuid.v4();
          console.log('生成新的UserId用于AgentConfig:', newAgentUserId);
          newVoiceChat.AgentConfig.UserId = newAgentUserId;
        }
      } catch (error) {
        console.error('重置AgentConfig.UserId失败:', error);
      }

      
      const { AppId, AppKey } = newRTCConfig;
      if (AppId && AppKey) {
        const key = new TokenManager.AccessToken(AppId, AppKey, newRTCConfig.RoomId, newRTCConfig.UserId);
        key.addPrivilege(Privileges.PrivSubscribeStream, 0);
        key.addPrivilege(Privileges.PrivPublishStream, 0);
        key.expireTime(Math.floor(new Date() / 1000) + (24 * 3600));
        newRTCConfig.Token = key.serialize();
      }
      
      // 设置SceneConfig属性
      newSceneConfig.id = newSceneId;
      newSceneConfig.botName = newVoiceChat?.AgentConfig?.UserId;
      newSceneConfig.isInterruptMode = newVoiceChat?.Config?.InterruptMode === 0;
      newSceneConfig.isVision = newVoiceChat?.Config?.LLMConfig?.VisionConfig?.Enable;
      newSceneConfig.isScreenMode = newVoiceChat?.Config?.LLMConfig?.VisionConfig?.SnapshoutConfig?.StreamType === 1;
      
      console.log("newVoiceChat",newVoiceChat);
      console.log("newVoiceCHat",newVoiceChat.Config.LLMConfig.CozeBotConfig);
      // 添加到Scenes中
      Scenes[newSceneId] = {
        SceneConfig: newSceneConfig,
        AccountConfig: newAccountConfig,
        RTCConfig: newRTCConfig,
        VoiceChat: newVoiceChat
      };
      
      console.log('创建新的场景配置实例:', newSceneId);
      
      // 返回新创建的配置实例
      return {
        scenes: [{
          scene: newSceneConfig,
          rtc: newRTCConfig
        }]
      };
    } else {
      // 如果sceneid不为空，则返回对应的配置实例
      const scene = Scenes[sceneid];
      if (!scene) {
        throw new Error(`场景 ${sceneid} 不存在`);
      }
      
      console.log('返回已存在的场景配置实例:', sceneid);
      
      const { SceneConfig, RTCConfig = {} } = scene;
      const { AppId, RoomId, UserId, AppKey, Token } = RTCConfig;
      
      // 如果配置不完整，则生成新的RoomId、UserId和Token
      if (AppId && (!Token || !UserId || !RoomId)) {
        RTCConfig.RoomId = scene.VoiceChat.RoomId = RoomId || uuid.v4();
        RTCConfig.UserId = scene.VoiceChat.AgentConfig.TargetUserId[0] = UserId || uuid.v4();
        
        if (AppKey) {
          const key = new TokenManager.AccessToken(AppId, AppKey, RTCConfig.RoomId, RTCConfig.UserId);
          key.addPrivilege(Privileges.PrivSubscribeStream, 0);
          key.addPrivilege(Privileges.PrivPublishStream, 0);
          key.expireTime(Math.floor(new Date() / 1000) + (24 * 3600));
          RTCConfig.Token = key.serialize();
        }
        
        SceneConfig.botName = scene.VoiceChat?.AgentConfig?.UserId;
        SceneConfig.isInterruptMode = scene.VoiceChat?.Config?.InterruptMode === 0;
        SceneConfig.isVision = scene.VoiceChat?.Config?.LLMConfig?.VisionConfig?.Enable;
        SceneConfig.isScreenMode = scene.VoiceChat?.Config?.LLMConfig?.VisionConfig?.SnapshoutConfig?.StreamType === 1;
      }
      
      return {
        scenes: [{
          scene: SceneConfig || {},
          rtc: RTCConfig
        }]
      };
    }}
  })
});

app.listen(process.env.PORT || 4118, () => {
  const port = process.env.PORT || 4118;
  console.log(`AIGC Server is running at http://localhost:${port}`);
});
