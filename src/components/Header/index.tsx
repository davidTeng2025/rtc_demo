/**
 * Copyright 2025 Beijing Volcano Engine Technology Co., Ltd. All Rights Reserved.
 * SPDX-license-identifier: BSD-3-Clause
 */

import { Button, Divider, Popover } from '@arco-design/web-react';
import { IconMenu } from '@arco-design/web-react/icon';
import NetworkIndicator from '@/components/NetworkIndicator';
import { useIsMobile } from '@/utils/utils';
import Logo from '@/assets/img/Logo.svg';
import styles from './index.module.less';

// const Disclaimer = 'https://www.volcengine.com/docs/6348/68916';
// const ReversoContext = 'https://www.volcengine.com/docs/6348/68918';
// const UserAgreement = 'https://www.volcengine.com/docs/6348/128955';

const company_bg = "https://www.aosmith-ailink.com/brand"  // 公司背景
const company_culture = "https://www.aosmith-ailink.com/brand?type=culture"  // 公司文化
const brand_story = "https://www.aosmith-ailink.com/brand?type=story"  // 品牌故事
const companyProds_fm = "https://www.aosmith-ailink.com/goods"  // 家用产品
const companyProds_bs = "https://cwp.aosmithcepc.cn/"  // 商用产品
const companySrv = "https://www.aosmith-ailink.com/service/commitment"  // 公司服务

interface HeaderProps {
  children?: React.ReactNode;
  hide?: boolean;
}

function Header(props: HeaderProps) {
  const { children, hide } = props;

  const MenuProps = [
    // {
    //   name: '免责声明',
    //   url: Disclaimer,
    // },
    // {
    //   name: '隐私政策',
    //   url: ReversoContext,
    // },
    // {
    //   name: '用户协议',
    //   url: UserAgreement,
    // },
    {
      name: '公司背景',
      url: company_bg,
    },
    {
      name: '公司文化',
      url: company_culture,
    },
    {
      name: '品牌故事',
      url: brand_story,
    },
    {
      name: '家用产品',
      url: companyProds_fm,
    },
    {
      name: '商用产品',
      url: companyProds_bs,
    },
    {
      name: '服务政策',
      url: companySrv,
    },
  ];

  return (
    <div
      className={styles.header}
      style={{
        display: hide ? 'none' : 'flex',
      }}
    >
      <div className={styles['header-logo']}>
        {useIsMobile() ? null : (
          <Popover
            content={
              <div className={styles['menu-wrapper']}>
                {MenuProps.map((menuItem) => (
                  <Button
                    type="text"
                    key={menuItem.name}
                    onClick={() => {
                      window.open(menuItem.url, '_blank');
                    }}
                  >
                    {menuItem.name}
                  </Button>
                ))}
              </div>
            }
          >
            <IconMenu className={styles['header-setting-btn']} />
          </Popover>
        )}
        <img src={Logo} alt="Logo" />
        <Divider type="vertical" />
        <span className={styles['header-logo-text']}>实时对话式 AI 体验馆</span>
        <NetworkIndicator />
      </div>
      {children}
      {useIsMobile() ? null : (
        <div className={styles['header-right']}>
          <div
            className={styles['header-right-text']}
            onClick={() =>
              window.open('https://www.aosmith-ailink.com/', '_blank')
            }
          >
            官网链接
          </div>
          <div
            className={styles['header-right-text']}
            onClick={() =>
              window.open(
                'https://www.aosmith-ailink.com/service#contact',
                '_blank'
              )
            }
          >
            联系我们
          </div>
        </div>
      )}
    </div>
  );
}

export default Header;
