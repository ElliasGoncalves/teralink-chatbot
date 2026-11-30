# Infrastructure

Cloud infrastructure for the Teralink project. This document records
what is configured manually in the AWS Console, so the setup is
reproducible and visible to anyone working on the project.

## AWS account

| Item | Value |
|---|---|
| Account name | Teralink |
| Root user email | admin@classone.ink |
| Default region | us-east-2 (Ohio) |
| Account plan | Free plan (6 months, USD 100 in credits) |

The account is dedicated to Teralink so that its cost and permissions
stay separate from other projects.

### Root user security

Multi-factor authentication (MFA) is enabled on the root user with a
TOTP authenticator app, registered as `TeraLink-root`. The root user is
reserved for account-level tasks only; day-to-day work uses IAM users.

## Cost control

A monthly cost budget notifies by email before spend becomes a problem.

| Item | Value |
|---|---|
| Budget name | teralink-monthly-budget |
| Type | Monthly cost budget |
| Amount | USD 10.00 per month |
| Scope | All AWS services |
| Notification | Email to admin@classone.ink |

The budget alerts on both actual and forecasted spend, so an unexpected
cost is caught before the end of the billing period.

Budget data can take up to 24 hours to populate after creation.