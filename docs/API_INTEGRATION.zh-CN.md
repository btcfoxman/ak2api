# AK2API 外部接口

## 鉴权

外部接口使用 `Authorization: Bearer <AK_API_KEY>` 或 `X-API-Key`。

## 视频任务

- 创建：`POST /v1/videos` 或 `POST /v1/videos/generations`
- 查询：`GET /v1/videos/{task_id}`
- 结果重定向：`GET /v1/videos/{task_id}/content`
- Responses 异步模式：`POST /v1/responses`、`GET /v1/responses/{id}`

请求支持 `prompt`、`model`、`duration`、`resolution`、`aspect_ratio`、`image_urls`、`video_urls`、`audio_urls`、`generate_audio`、`web_search`、`video_extend`、`all_in_one_reference` 和 `negative_prompt`。

通过 `GET /v1/models` 查询模型与别名。管理设置中的 `AK Model Map` 可以自定义别名，目标为返回的模型 ID。下表列出本次新增或更新的模型。素材列依次表示图片、视频、音频的数量上限。

| 调用名或短名 | 输出秒数 | 可用分辨率 | 素材 | 帧模式 |
| --- | --- | --- | --- | --- |
| `sd-2-5` | 4～30 | 480p、720p、1080p、4k | 30 / 10 / 10 | 首尾 |
| `sd-2-5-480p-draft`、`sd-2-5-480p-preview` | 4～30 | 480p | 30 / 10 / 10 | 首尾 |
| `sd-2-5-flash` | 4～30 | 480p、720p | 10 / 1 / 5 | 首尾 |
| `sd-2-6` | 4～30 | 720p、1080p、4k | 30 / 10 / 10 | 首尾 |
| `sd-2-6-flash` | 4～30 | 720p、1080p | 10 / 5 / 5 | 首尾 |
| `happywan`、`happywan-prime` | 2～45 | 480p、720p、1080p | 50 / 10 / 10 | 首尾 |
| `muse-video-2` | 4～30 | 720p | 20 / 0 / 5 | 首帧 |
| `magi-2-1080p`、`magi-2` | 4～30 | 1080p | 10 / 5 / 5 | 首尾 |
| `kling-4.0` | 3～30 | 720p、1080p | 10 / 5 / 3，合计最多 15 | 首尾 |
| `kling-4.0-flash` | 3～20 | 720p | 10 / 5 / 0 | 首帧 |
| `kling-pre-4.5` | 3～45 | 480p、1080p | 仅帧 | 首尾 |
| `pixverse-v7` | 3～60 | 480p、720p、1080p、2k | 30 / 5 / 5 | 首帧 |
| `flux-3-video` | 5～20 | 720p、1080p | 仅帧 | 首尾 |
| `akool-orion-1.5` | 4～15 | 480p、720p、1080p | 10 / 1 / 0，有视频时最多 4 图 | 首尾 |

- 分辨率后缀固定档位，如 `sd-2-6-4k`、`happywan-prime-1080p` 和 `kling-pre-4.5-480p`。显式传入冲突档位返回 422。无后缀 SD 短名固定 720p。需要随请求选择档位时使用 `doubao-seedance-2-6` 等完整 ID。
- 未上传素材时，上表模型使用原生文生视频。普通 `image_urls` 作为参考图，只有 Kling 4.5 Preview 和 FLUX 3 Video 自动将一至两张图作为首尾帧。显式使用 `first_frame`、`last_frame` 或 `mode=i2v`、`mode=i2v_first_last` 绑定帧，不能与其他参考素材混用。
- Seedance 2.6 系列及 Magi 2 的音视频每段至少 2 秒，每类合计最多 30 秒。Seedance 2.6 携带视频时支持 `omni_reference_task_type`，取值为 `auto`、`reference`、`edit` 或 `extend`。Seedance 2.5 Flash 的视频最多 15 秒，音频合计最多 30 秒。
- HappyWan 系列每段音视频至少 2 秒，每类合计最多 45 秒。PixVerse V7 每段至少 3 秒，每类最多 30 秒。Kling 4.0 Flash 视频合计最多 20 秒。单文件还受服务端 `AK_MEDIA_MAX_BYTES` 限制。
- Akool 当前未提供 HappyWan Prime 或 Kling 4.0 的 4K 档位。Muse Video 2 的网页上传槽仅开放图片和音频。上述模型不接受 HDR 参数。

### 参考视频计量

Leo 查询 `GET /v1/videos/{task_id}`，Lingya 查询 `GET /api/v3/contents/generations/tasks/{task_id}`。两者都可直接核对顶层 `id`、`status` 和 `billing_usage`。后者保留原有 `code`、`data` 封装。成功回执示例节选如下。

```json
{
  "id": "gen_example",
  "status": "succeeded",
  "billing_usage": {
    "version": 1,
    "input_video_seconds": 5.625,
    "input_video_seconds_source": "verified"
  }
}
```

只统计实际提交的参考视频，使用 Akool 上传回执的毫秒时长。缺失时用本次上传的文件探测。去重、按上限截取后逐条求和，排除音频、图片和输出时长。无参考视频返回 `0` 与 `none`。未成功、上传记录不完整或任一视频无法核实时省略整个字段。调用方声明的时长和账单均不参与计算。

### 其他模型

Wan 3.0 的输出时长 `duration` 支持 4～30 秒的整数值，包含 16～30 秒。

模型调用名为 `kling-4.0`、`vidu-q4`，并兼容对应上游 reference 模型名：

| 模型 | 输出时长 | 分辨率 | 参考素材 |
| --- | --- | --- | --- |
| kling-4.0 | 3～30 秒 | 720p / 1080p | 最多10图、5视频、3音频，合计15项 |
| vidu-q4 | 3～16 秒 | 540p / 720p / 1080p / 2k / 4k | 最多12图、3音频，合计15项；不支持视频参考 |

Kling 音频每条 5～30 秒，视频每条至少3秒且合计不超过30秒；Vidu 音频仅MP3、每条3～12秒。
多条音频逐条校验，不把音频时长相加作为上述上限。Kling 默认音画同出，不向上游发送其不支持的音频开关；参考音频单独传递。
未指定参数时 Kling 默认10秒/720p/自适应，Vidu 默认5秒/720p/16:9。Vidu 支持无图请求，不插入合成黑图。

提交成功后固定查询已受理的资源，不因 SSE 断开或暂未查询到资源而重提。
每轮先读取最近记录，再限量续查历史游标；连续查询能够越过原来的最近100条边界。
查询状态与生成状态分开记录，素材格式、时长和内容审核错误分别归一化。

状态包括 `queued`、`preparing`、`submitted`、`running`、`succeeded`、`failed`、`expired`。成功时 `data[].url` 为视频地址；失败时对外返回稳定中文错误，上游原始错误只在控制台任务详情中显示。

## 账号同步

账号登录并验证身份后，系统会在该账号的 Akool 浏览器中预确认内容上传提示，并回读确认结果。
官网机制是浏览器本地的 `akool-generation-consent=true`，没有后台确认接口或服务端协议版本。
已确认的浏览器不会重复写入。`tos_hash`、`tos_accepted_at` 仅记录本地机制摘要与确认时间，不代表服务器协议回执。
预确认不点击生成按钮，也不执行弹窗 Continue 所带的恢复生成动作；失败时账号保持协议待确认状态。
已经受理的任务仍可继续查询，不会因本地提示的状态变化而重新提交。

控制台账号操作中的“人工验证”通过原生 CDP 操作原有浏览器，可手动完成 Cloudflare
验证后保存会话。对应 `/api/accounts/{id}/browser` 系列接口只允许管理会话访问，
截图不缓存，不对外暴露 Cookie、令牌或任意脚本执行能力。

`POST /api/accounts/sync` 使用 `AK_SYNC_TOKEN`，支持同步 `email`、`password`、`cookie_header`、`cookie_records`、`proxy_url`、`max_concurrency` 和 `auto_login`。相同邮箱更新现有账号，不重复创建。
