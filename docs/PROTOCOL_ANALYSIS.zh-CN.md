# Akool 协议链路摘要

## 2026-12-23 视频模型与计量

通过 [Akool 模型目录](https://akool.com/interface/content-api/api/v7/content/aigModel/mergedList) 和 [视频编辑器](https://akool.com/zh-cn/apps/image-to-video/edit) 公开脚本核对。以下为只读协议依据，未执行付费生成。

| 证据 | SHA-256 |
| --- | --- |
| mergedList | `2a657cb30b293f6abd76f8ddddd385fc95dd0b06a08df31a6c4f26269e91d2eb` |
| 1_phq9rrj64gx.js，提交字段 | `cf85a9fbe598ba46bb4026726f92134c51ca181130911daf3e93e6892ee39cf3` |
| 0h4dkx9a36-aq.js，素材组装 | `36cbf7dcaf9a8a49830acba26f9b2d9a0ae34b9c88644f93408065f2895d0e99` |
| 1opzfjm489fh-.js，素材 ID | `f30b81df8db6fad769c37bddd8f62aa3c9823282789c5a8c5c42351488337ed0` |

按 `modes[].routing` 和上传结果选择询价、生成共用的 `model_name`。帧模式使用字符串 `imageUrl` 和可选 `lastImage`，参考模式使用图片数组、单个或多个 `videoUrl`、`reference_audio_urls`。对应的 `media_profiles` 仅包含 `imageUrl` 和 `videoUrl` 的 ID 数组。Muse Video 2 虽然有通用的 `params.videos`，但其网页 `ui_config.subtitle` 和 `media_input_schema.slots` 都只提供图片与音频。

上传记录的 `duration_ms` 与提交请求一并保存在 `upstream_request_json` 中。查询成功任务时对比实际提交的 URL、顺序和归一化后的视频数量。无完整记录的历史任务不补零，不重复下载，也不读取调用方的计量字段。

上表协议涉及的原生多模式型号在上传前使用所选账号重新读取目录，逐项核对模式、变体、时长和分辨率。FLUX 3 双帧的隐藏变体必须另有明确尾帧路由。没有匹配记录就终止，后续仍需通过动态询价。目录可用不代表该组合已有付费成品。

## 早期协议

2026-11-09 账号浏览器的补充记录确认：

- 首次生成前的 “Before you continue” 内容权利确认由前端读取
  `localStorage["akool-generation-consent"]`，值为 `"true"` 表示已确认。
  当前组件没有后台接受接口或服务端协议版本。登录身份验证成功后，在同一浏览器
  写入并回读该标记；已有标记保持不变。本地机制摘要仅供审计，不作为上游回执。
  不点击 Continue，因为它会恢复先前被拦截的生成操作。查询已受理任务不依赖该标记。
- Kling 4.0 使用 `kwaivgi/kling-v4.0/reference-to-video`，Vidu Q4 使用
  `vidu/q4-preview/reference-to-video`；两者的 `model_mode` 均为 `references`。
  Kling 提交不传 `audio_type` 或 `generate_audio`，保留默认音画同出；询价单独使用
  官网的 `options.generate_audio=false`。Vidu 不接受参考视频，参考音频仅接受 MP3。
  两者的音频时长限制按每条素材校验，而非累计；具体能力由模型目录公开。
- 上传后的 profile `duration` 单位为毫秒。HTTP 200 的提交仍可能以业务码 1003
  拒绝参数，不能据此认定已受理，也不能把素材拒绝当成登录失效。
- 官网账户级 SSE 事件只触发资源列表刷新，不提供按任务 ID 查询的新接口。
  程序继续按资源 ID 查询列表：每轮检查最近页并续查最多四个历史页，跨轮保留
  同一账号、同一资源的游标。暂未找到时继续查询，不重放生成提交。
- 已受理任务的 `video_status=4` 是明确失败；图片格式拒绝按素材错误返回。
  `video_status=0` 不能被外层资源 `status=3` 覆盖而误报生成完成。

实现依据为 2026-08-27 原生 CDP 记录，不使用 Playwright。敏感 Cookie、JWT、上传签名和账密不进入仓库。

1. 浏览器在 `akool.com` 登录，网站脚本提交账密、动态 Turnstile token 和浏览器信息。
2. `GET /interface/user-api/api/v6/verify/user` 校验 Cookie 会话。
3. `GET /interface/faceswap-api/api/v1/faceswap/user/info` 获取 `credit` 与 `lock_credit`。
4. 素材链路为 upload signature、S3 PUT、profile create。
5. `POST /interface/content-api/api/v7/content/calculateFee` 动态询价，固定积分模式。
6. `POST /interface/content-api/api/v7/content/image2Video/createBySourcePrompt/batch` 提交。
7. `GET /interface/content-api/api/v6/content/resourceResult/list` 按资源 `_id` 轮询，`video_status` 1/2/3 分别为提交、处理、完成。
8. 完成结果优先读取 `external_video`，其次 `video`。

含视频素材的全能参考请求必须同时携带 `prompt_info(type=video)`、提示词中的
`{{video_profile_id}}` 引用和 `videoUrl`。`videoUrl` 在单视频时为字符串，多个
视频时为数组；不要把任务结果中的 `reference_video_urls` 当作提交字段。
Seedance 2.5 使用 `doubao/seedance-2-5/reference-to-video`，并携带
`video_extend=false`、`all_in_one_reference=true`。其素材上限为 30 图、10 视频、
10 音频，视频与音频累计时长分别不超过 30 秒。

2026-08-30 的补充 CDP 记录确认：

- Wan 3.0 使用 `alibaba/wan-3.0/image-to-video`，分辨率值保持为
  `480P`、`720P`、`1080P`，提交包含 `audio_type=1`、
  `all_in_one_reference=true` 和 `generate_audio=true`。
- Minimax H3 使用 `minimax/h3/reference-to-video`，而不是
  `minimax/h3/image-to-video`。分辨率为 `768P` 或 `2k`，提交包含
  `audio_type=3`，不传 `generate_audio`、`all_in_one_reference`、`web_search`，
  但图片、视频和参考音频仍通过 `imageUrl`、`videoUrl`、
  `reference_audio_urls` 传递。
- Seedance 2.0 即使包含视频素材，仍使用
  `doubao-seedance-2-0-260128/image-to-video`；标准版和 Fast 版提交
  `web_search=true`。
- UI 的自适应画幅不会提交 `ratio` 字段；指定画幅时才提交实际比例。
- `calculateFee` 中素材 ID 分别放入 `image_profile_ids` 与
  `video_profile_ids`，没有对应素材时省略该字段。

提交接口返回业务码 `1104`（`your credits is not enough`）时，当前账号的余额
快照已不可信。任务会刷新该账号余额、释放并发槽位与预扣额度、排除该账号，
随后在新账号下重新上传素材并再次询价、提交。

SSE 在记录中出现 HTTP/2 协议错误，因此实现以资源列表轮询为准。提交接口 HTTP 200 仍需检查业务 `code == 1000` 和非空 `successList`。

## 查询限流与账号并发

任务取得资源 ID 后，查询接口的 HTTP 429、业务限流消息（例如
`Too many requests from your IP, please retry after 28 seconds`），以及临时网络或
HTTP 服务端错误都不代表生成失败。任务保持运行，保留原账号并发槽位和积分预扣，
按 `Retry-After` 或消息中的等待秒数重试查询；连续查询错误会退避，仍受任务总超时限制。
重试查询不会重新提交生成。生成结果明确失败时，继续按失败处理。

历史上被限流误判失败且保留了账号和资源 ID 的任务，点击重试会恢复原任务查询。
提交接口本身不自动重放，以免重复创建任务。

账号槽位按任务持久化，重复获取或释放不会重复增减并发计数。启动时先恢复已有任务的
占用，再调度新任务；已提交任务继续使用原账号，即使账号后来禁用或并发上限降低。
账号同步未指定 `max_concurrency` 时保留已有设置。

## 每日签到

2026-09-05 原生 CDP 记录确认签到链路：

1. `GET /interface/faceswap-api/api/v6/content/sign/stats` 查询当天状态。
2. 仅在 `today_signed=false` 且 `can_checkedin=true` 时，无请求体调用
   `POST /interface/faceswap-api/api/v6/content/sign`。
3. 签到成功后重新调用账号信息接口，刷新 `credit`、`sign_reward_stats` 和
   `last_daily_credit_add_time`。

签到 POST 不自动重放。实现先以 UTC 日期和本地保存的 `last_sign` 去重，再以上游状态为准，
并复用账号 Cookie 与固定代理。低余额自动禁用判断在签到及余额刷新之后执行，避免尚可领取奖励的账号被提前禁用。
