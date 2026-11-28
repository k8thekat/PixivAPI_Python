# Auth

Handled by [`Base.login()`](../../pixivapi/base.py) and [`Base.get_auth_headers()`](../../pixivapi/base.py).

---

## `POST https://oauth.secure.pixiv.net/auth/token`

Exchanges a refresh token for a one hour access token.

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `client_id` | `str` | yes | shipped constant | The iOS app client id. |
| `client_secret` | `str` | yes | shipped constant | The iOS app client secret. |
| `grant_type` | `str` | yes | `refresh_token` | Only `refresh_token` is usable in practice. |
| `refresh_token` | `str` | yes | — | Your long lived token. |
| `include_policy` | `bool` | no | `true` | Includes the privacy policy block in the response. |

**Returns** `AuthResponse` — `access_token`, `expires_in` (3600), `token_type`, `scope`,
`refresh_token`, `user`.

> [!NOTE]
> `client_id` and `client_secret` are compiled into the iOS app and identical for every user. They
> are not issued per developer and there is nothing to register for.

> [!WARNING]
> **Every grant sends back a `refresh_token`. It may not be the token you sent.** Persist it.
> `Base.login()` writes it back onto `APIParams.refresh_token`, but it does not rewrite your `.ini`.
> Pass `token_path`, or set `TOKEN_FILE` in the `.ini`, and a new refresh token is saved to that file.

> [!WARNING]
> `grant_type=password` is dead. Pixiv captcha-gates password login, so the initial refresh token
> must be minted through a browser OAuth PKCE flow. There is no headless path.

---

## Required headers

Every request, including the token grant itself.

| Header | Value | Notes |
|---|---|---|
| `User-Agent` | `PixivIOSApp/7.13.3 (iOS 14.6; iPhone13,2)` | A browser UA is rejected. |
| `App-OS` | `ios` | |
| `App-OS-Version` | `14.6` | Should agree with the `User-Agent`. |
| `Referer` | `https://app-api.pixiv.net/` | |
| `Accept-Language` | `en_US` | Controls whether `tags[].translated_name` is populated or `null`. |
| `X-Client-Time` | `%Y-%m-%dT%H:%M:%S+00:00` | Current UTC. |
| `X-Client-Hash` | `md5(X-Client-Time + hash_secret)` | Hex digest. |
| `Authorization` | `Bearer <access_token>` | Not sent on the token grant. |

`hash_secret` is the static salt `28c1fdd170a5204386cb1313c7077b34f83e4aaf4aa829ce78c231e05b0bae2c`,
lifted from the app binary. It is an integrity check rather than a secret and has not rotated in years.

---

## `GET v1/user/me/state`

Account state for the authenticated user — mail authorisation, policy agreement, R-18 visibility.

No parameters.

**Returns** UNK — no client types this response.

---

## `POST v1/mail-authentication/send`

Triggers the account verification email.

No parameters.

**Returns** UNK — no client types this response.

> [!WARNING]
> Sends a real email. Not something to call while testing.
