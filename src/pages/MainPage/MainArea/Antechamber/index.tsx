/**
 * Copyright 2025 Beijing Volcano Engine Technology Co., Ltd. All Rights Reserved.
 * SPDX-license-identifier: BSD-3-Clause
 */

import { useDispatch, useSelector } from 'react-redux';
import { isMobile } from '@/utils/utils';
import InvokeButton from '@/pages/MainPage/MainArea/Antechamber/InvokeButton';
import { useJoin, useScene } from '@/lib/useCommon';
import AIChangeCard from '@/components/AiChangeCard';
import { updateFullScreen } from '@/store/slices/room';
import style from './index.module.less';
import { RootState } from '@/store';
import { useState } from 'react';
import DotsLoading from '@/components/Loading/DotsLoading';

function Antechamber() {
  const dispatch = useDispatch();
  const room = useSelector((state: RootState) => state.room);
  const [selectedVoice, setSelectedVoice] = useState<string>('zh_male_yangguangqingnian_emo_v2_mars_bigtts');
  const [joining, dispatchJoin] = useJoin(selectedVoice); // 传递选中的音色
  const { isScreenMode } = useScene();
  
  const handleJoinRoom = () => {
    dispatch(updateFullScreen({ isFullScreen: !isMobile() && !isScreenMode })); // 初始化
    if (!joining) {
      dispatchJoin();
    }
  };

  return (
    <div className={`${style.wrapper} ${isMobile() ? style.mobile : ''}`}>
      <AIChangeCard onVoiceChange={setSelectedVoice} />
      <InvokeButton onClick={handleJoinRoom} loading={joining} className={style['invoke-btn']} />
      {joining && (
        <div className={style.loadingContainer}>
          <DotsLoading />
          <span className={style.loadingText}>正在连接房间，请稍候...</span>
        </div>
      )}
      {isMobile() ? null : (
        <div className={style.description}>Powered by 豆包大模型和火山引擎视频云 RTC</div>
      )}
    </div>
  );
}

export default Antechamber;
