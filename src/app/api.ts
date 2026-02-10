/**
 * Copyright 2025 Beijing Volcano Engine Technology Co., Ltd. All Rights Reserved.
 * SPDX-license-identifier: BSD-3-Clause
 */

/**
 * @brief Basic APIs
 */
export const BasicAPIs = [
  {
    action: 'getScenes',
    apiPath: '/getScenes',
    method: 'POST',
  },
  {
    action: 'getVoiceList',
    apiPath: '/getVoiceList',
    method: 'POST',
  },
] as const;

/**
 * @brief Basic APIs
 */
export const AigcAPIs = [
  {
    action: 'StartVoiceChat',
    apiPath: '/proxy',
    method: 'POST',
  },
  {
    action: 'StopVoiceChat',
    apiPath: '/proxy',
    method: 'POST',
  },
] as const;
