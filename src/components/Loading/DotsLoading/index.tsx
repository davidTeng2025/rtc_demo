/**
 * Copyright 2025 Beijing Volcano Engine Technology Co., Ltd. All Rights Reserved.
 * SPDX-license-identifier: BSD-3-Clause
 */

import { memo } from 'react';
import styles from './index.module.less';

interface IDotsLoadingProps extends React.HTMLAttributes<HTMLDivElement> {
  loading?: boolean;
  dotCount?: number;
  color?: string;
}

function DotsLoading(props: IDotsLoadingProps) {
  const { loading = true, dotCount = 3, color = 'rgba(148, 116, 255, 1)', className = '', ...rest } = props;
  
  return (
    <div className={`${styles.loader} ${className}`} {...rest}>
      {Array(dotCount)
        .fill(0)
        .map((_, index) => (
          <div
            key={index}
            className={`${styles.dot} ${loading ? styles.blinking : ''}`}
            style={{
              animationDelay: `${index * 0.3}s`,
              backgroundColor: color,
            }}
          >
            ·
          </div>
        ))}
    </div>
  );
}

export default memo(DotsLoading);







