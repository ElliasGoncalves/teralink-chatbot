# Infrastructure

Cloud infrastructure for the Teralink project. This document records what is configured manually in the AWS Console, so the setup is reproducible and visible to anyone working on the project.

## AWS account

| Item | Value |
|---|---|
| Account name | Teralink |
| Root user email | admin@classone.ink |
| Default region | us-east-2 (Ohio) |
| Account plan | Free plan (6 months, USD 100 in credits) |

The account is dedicated to Teralink so that its cost and permissions stay separate from other projects.

### Root user security

Multi-factor authentication (MFA) is enabled on the root user with a TOTP authenticator app, registered as `TeraLink-root`. The root user is reserved for account-level tasks only; day-to-day work uses IAM users.

### IAM users

| Item | Value |
|---|---|
| User | elias-admin |
| Group | admins |
| Group policy | AdministratorAccess (AWS managed) |
| Console access | Yes, with MFA |

Permissions are attached to the group, not directly to the user, so access can be managed by job function.

## Cost control

A monthly cost budget notifies by email before spend becomes a problem.

| Item | Value |
|---|---|
| Budget name | teralink-monthly-budget |
| Type | Monthly cost budget |
| Amount | USD 10.00 per month |
| Scope | All AWS services |
| Notification | Email to admin@classone.ink |

The budget alerts on both actual and forecasted spend, so an unexpected cost is caught before the end of the billing period. Budget data can take up to 24 hours to populate after creation.

The OpenAI project has its own monthly spend alert (USD 10) and an allow-list of models, so the API key can only call the models the service uses.

## Chatbot API deployment

The FastAPI app runs on AWS Lambda behind an API Gateway HTTP API. Mangum adapts API Gateway events to the ASGI app.

| Item | Value |
|---|---|
| Lambda function | teralink-chatbot |
| Runtime | Python 3.12, x86_64 |
| Handler | app.main.handler |
| Memory / timeout | 512 MB / 60 seconds |
| Environment variables | OPENAI_API_KEY, APP_ENV=production |
| API type | API Gateway HTTP API |
| Routes | ANY /teralink-chatbot, ANY /{proxy+} |
| Stage | $default (automatic deployment) |
| Deployment package | S3 bucket teralink-artifacts-elias (private) |

### Building the deployment package

The package is larger than the 10 MB direct-upload limit, so it is uploaded to S3 first. Only runtime dependencies from `requirements.txt` are included; development tools are in `requirements-dev.txt`.

Remove the previous build first, so no stale files are packaged:

```
Remove-Item -Recurse -Force build, lambda.zip
pip install -r requirements.txt --platform manylinux2014_x86_64 --only-binary=:all: --python-version 3.12 --implementation cp --target build
Copy-Item -Recurse app build\app
python -c "import shutil; shutil.make_archive('lambda', 'zip', 'build')"
```

Then upload `lambda.zip` to the S3 bucket and update the function code from the S3 location (Code → Update → Amazon S3 location). Lambda does not pick up a new S3 object automatically; the function code must be updated each time.

### Known limitations

- The API is public with no authentication yet; usage is limited by API Gateway throttling.
- Conversation history is stored in memory and is lost when the Lambda environment is recycled.
- API Gateway HTTP APIs have a hard 30-second integration timeout. The Lambda timeout is 60 seconds, but requests through the API are cut at 30 seconds.

## Voice layer

The voice endpoints run in the same Lambda function as the text chat.

| Item | Value |
|---|---|
| Endpoints | POST /voice/transcribe, POST /voice/speak, POST /voice/chat |
| Speech-to-text model | gpt-4o-mini-transcribe |
| Text-to-speech model | gpt-4o-mini-tts (voice: alloy, MP3 output) |
| Upload format | multipart/form-data (requires python-multipart) |
| Audio formats | mp3, wav, m4a, webm |
| Max audio size | 5 MB |
| Voice chat response | JSON with transcript, reply, session_id and base64 MP3 |

A full voice chat round trip (speech-to-text, LLM, text-to-speech) took about 6 seconds in production during testing, well within the 30-second API Gateway limit.

## API protection and custom domain

| Item | Value |
|---|---|
| Throttling ($default stage) | Rate limit 1 request/second, burst limit 5 |
| Over-limit response | HTTP 429 Too Many Requests |
| Custom domain | api.teralink.dev (Regional, TLS 1.2) |
| TLS certificate | AWS Certificate Manager, us-east-2, DNS validation |
| API mapping | teralink-chatbot-API, stage $default, no base path |
| DNS provider | Namecheap |

Throttling uses a token bucket: the burst limit is the bucket size and the rate limit is how fast it refills. Normal users never notice it; scripts sending many requests are rejected before reaching Lambda.

DNS records in Namecheap:

- CNAME for ACM certificate validation (required for automatic renewal)
- CNAME `api` pointing to the API Gateway regional domain name