/**
 * Copyright 2025 Beijing Volcano Engine Technology Co., Ltd. All Rights Reserved.
 * SPDX-license-identifier: BSD-3-Clause
 */

import { useDispatch, useSelector } from 'react-redux';
import { RootState } from '@/store';
import CheckScene from './CheckScene';
import { SceneConfig, updateScene, updateSelectedVoiceAvatar } from '@/store/slices/room';
import { useScene } from '@/lib/useCommon';
import style from './index.module.less';
import { useEffect, useState } from 'react';
import Apis from '@/app/index';

// 定义音色选项类型
interface VoiceOption {
  voiceType: string;
  imgUrl: string;
  name: string; // 用于显示的名称
}

interface AIChangeCardProps {
  onVoiceChange?: (voice: string) => void;
}

function AIChangeCard(props: AIChangeCardProps) {
  const { onVoiceChange } = props;
  const { scene, sceneConfigMap } = useSelector((state: RootState) => state.room);
  const dispatch = useDispatch();
  const { icon, isVision } = useScene();
  const Scenes = Object.keys(sceneConfigMap).map(key => sceneConfigMap[key]);
  
  // 音色选择相关状态
  const [voiceOptions, setVoiceOptions] = useState<VoiceOption[]>([]);
  const [selectedVoice, setSelectedVoice] = useState<string>('zh_male_yangguangqingnian_emo_v2_mars_bigtts');
  
  // 当选中的音色发生变化时，通知父组件并更新Redux store
  useEffect(() => {
    if (onVoiceChange) {
      onVoiceChange(selectedVoice);
    }
    
    // 更新Redux store中的选中音色头像
    const selectedVoiceOption = voiceOptions.find(option => option.voiceType === selectedVoice);
    if (selectedVoiceOption) {
      dispatch(updateSelectedVoiceAvatar({ selectedVoiceAvatar: selectedVoiceOption.imgUrl }));
    }
  }, [selectedVoice, onVoiceChange, voiceOptions, dispatch]);
  
  // 获取音色列表
  useEffect(() => {
    const fetchVoiceList = async () => {
      try {
        // 调用后端接口获取音色列表
        const res: any = await Apis.Basic.getVoiceList({});
        setVoiceOptions(res.voiceList);
        // 设置默认选中的音色为第一个
        if (res.voiceList.length > 0) {
          setSelectedVoice(res.voiceList[0].voiceType);
        }
      } catch (error) {
        console.error('获取音色列表失败:', error);
        // 如果获取失败，使用预设的音色数据
        const presetVoiceList = [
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
        setVoiceOptions(presetVoiceList);
      }
    };
    
    fetchVoiceList();
  }, []);
  
  const handleChecked = (checkedScene: string) => {
    dispatch(updateScene(checkedScene));
  };

  return (
    <div className={style.card}>
      <div className={style.avatar}>
        <img id="avatar-card" src={icon} alt="Avatar" />
      </div>
      <div className={style.title}>
        <div>Hi，我是您专属的AI舒居顾问</div>
        <div className={style.desc}>
          {isVision ? <>支持豆包 Vision 模型和 深度思考模型，</> : ''}
          超多对话场景等你开启
        </div>
      </div>
      
      <div className={style.sceneContainer}>
        {/* 音色选择组件 */}
        {voiceOptions.map((voice: VoiceOption) => (
          <CheckScene
            key={voice.voiceType}
            icon={voice.imgUrl}
            title={voice.name}
            checked={voice.voiceType === selectedVoice}
            onClick={() => setSelectedVoice(voice.voiceType)}
          />
        ))}
        
        {/* 场景选择组件 */}
        {/* {Scenes.map((key: SceneConfig) =>
          <CheckScene
            key={key.name}
            icon={key.icon}
            title={key.name}
            checked={key.id === scene}
            onClick={() => handleChecked(key.id)}
          /> */}
        {/* )} */}
      </div>
    </div>
  );
}

export default AIChangeCard;
