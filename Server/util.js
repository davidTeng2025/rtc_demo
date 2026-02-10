/**
 * Copyright 2025 Beijing Volcano Engine Technology Co., Ltd. All Rights Reserved.
 * SPDX-license-identifier: BSD-3-Clause
 */
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');

const judgeMethodPath = (method) => {
    return (ctx, pathname) => ctx.method.toLowerCase() === method && ctx.url.startsWith(`/${pathname}`);
}

const readFiles = (dir, suffix) => {
    const scenes = {};
    fs.readdirSync(path.join(__dirname, dir)).map((p) => {
        const data = JSON.parse(fs.readFileSync(path.join(__dirname, dir, p)));
        scenes[p.replace(suffix, '')] = data;
    });
    return scenes;
}

const assert = (expression, msg) => {
    if (!!!expression || expression?.includes?.(' ')) {
        console.log(`\x1b[31m校验失败: ${msg}\x1b[0m`)
      throw new Error(msg);
    }
}

const wrapper = async ({
    ctx,
    method = 'post',
    apiName,
    logic,
    containResponseMetadata = true,
}) => {
    if (judgeMethodPath(method)(ctx, apiName)) {
        const ResponseMetadata = { Action: apiName };
        try {
            const res = await logic();
            ctx.body = containResponseMetadata ? {
                ResponseMetadata,
                Result: res,
            } : res;
        } catch (e) {
            ResponseMetadata.Error = {
                Code: -1,
                Message: e?.toString(),
            };
            ctx.body = {
                ResponseMetadata,
            }
        }
    }
}

const deepAssert = (params = {}, prefix = '') => {
    if (typeof params === 'object') {
        Object.keys(params).forEach(key => {
            assert(params[key], `${prefix}: ${key} 不能为空, 请修改 /Server/sensitive.js`);
            deepAssert(params[key], `${prefix}: ${key}.`);
        })
    }
}

/**
 * 验证回调签名
 * @param {string} secretKey - 用于签名的密钥
 * @param {string} body - 请求体内容
 * @param {string} signature - 请求头中的签名
 * @param {string} algorithm - 签名算法，默认为 sha256
 * @returns {boolean} 签名是否有效
 */
const verifySignature = (secretKey, body, signature, algorithm = 'sha256') => {
    try {
        // 创建HMAC哈希对象
        const hmac = crypto.createHmac(algorithm, secretKey);
        
        // 更新哈希对象的数据
        hmac.update(body);
        
        // 计算签名
        const calculatedSignature = hmac.digest('base64');
        
        // 检查签名长度是否匹配
        if (Buffer.from(calculatedSignature).length !== Buffer.from(signature).length) {
            return false;
        }
        
        // 比较签名（使用定时安全的比较函数防止时序攻击）
        return crypto.timingSafeEqual(Buffer.from(calculatedSignature), Buffer.from(signature));
    } catch (error) {
        console.error('签名验证失败:', error);
        return false;
    }
};

module.exports = {
    wrapper,
    assert,
    readFiles,
    verifySignature,
}