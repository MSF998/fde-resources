# AWS Solutions Architect Associate notes: IAM and AWS CLI

**Source:** AWS Certified Solutions Architect Associate course, section 4, IAM & AWS CLI

Main points from the course's IAM & AWS CLI section (lessons 1 to 19, without lesson 12), for building and interviews.

## Users, groups and policies

IAM (Identity and Access Management) is where you create users, put them in groups and decide what they may do. It is a **global service**: there is no region to select, and a user you create is available everywhere.

### Root account vs IAM users

- The **root account** is created by default with the AWS account. Use it only to set the account up, and never share it.
- For everyday work create **IAM users**, one per physical person in the organisation.

### Groups

- Groups contain **only users**, never other groups.
- A user can be in no group (allowed, not best practice), one group or several.

| User | Groups |
| --- | --- |
| Alice, Bob | Developers |
| Charles | Developers, Audit |
| David | Operations, Audit |
| Edward | Operations |
| Fred | None |

### How permissions reach a user

- A **policy** is a JSON document that says what is allowed or denied. It is configuration, not programming.
- Attach it to a group and every member inherits it. This is the easiest way to manage permissions.
- A policy can also be attached **directly** to a user, or written as an **inline policy** that belongs to that one user.
- A user's permissions add up from all of these. Charles gets the Developers policy and the Audit policy.
- **Least privilege:** give only the permissions the user needs. Too much access is a security risk and can run up a large bill.

### Policy structure

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": ["iam:ListUsers", "iam:GetUser"],
      "Resource": "*"
    }
  ]
}
```

| Element | Meaning | Required |
| --- | --- | --- |
| `Version` | Policy language version, usually `2012-10-17` | Include it |
| `Id` | Identifier for the policy | Optional |
| `Statement` | One or more permission rules | Yes |
| `Sid` | Identifier for one statement | Optional |
| `Effect` | `Allow` or `Deny` | Yes |
| `Principal` | Which account, user or role the policy applies to | Only in some policy types |
| `Action` | The API calls allowed or denied | Yes |
| `Resource` | What the actions apply to, for example a bucket | Yes |
| `Condition` | When the statement applies | Optional |

- `*` means anything. `Allow` on action `*` and resource `*` is what **AdministratorAccess** does.
- Wildcards also group API calls: `iam:Get*` covers every call starting with `Get`. **IAMReadOnlyAccess** is built from `Get*`, `List*` and a few others.
- You can write your own policy with the **visual editor** or the **JSON editor**.
- For the exam, be sure of `Effect`, `Principal`, `Action` and `Resource`.

### Hands on: users, groups and policies

1. Create user `Stephane` with console access, create an `admin` group with AdministratorAccess, and add the user to it.
2. Optionally set an **account alias** to get a friendlier sign-in URL. It must be unique.
3. Sign in as the IAM user in a private browser window, so root and IAM user stay open side by side.
4. Remove the user from `admin`: listing users now gives **access denied**.
5. Attach IAMReadOnlyAccess directly: listing users works again, creating a group does not.
6. Add a `developers` group with another policy. The user now has three policies: two inherited from groups and one attached directly.

**Tags** are optional key and value metadata (for example `department = engineering`) that you can add to users and many other AWS resources.

**Interview line:** "IAM is global. I avoid the root account, create one user per person, grant permissions through groups with JSON policies that state effect, action and resource, and give only the least privilege each person needs."

## Protecting accounts: password policy and MFA

### Password policy

A strong password policy helps against brute force attacks. In IAM, under account settings, you can:

- set a minimum length
- require uppercase, lowercase, numbers and non-alphanumeric characters
- let IAM users change their own passwords, or not
- expire passwords (for example every 90 days), optionally requiring an administrator reset
- prevent password reuse

### Multi-factor authentication (MFA)

- MFA is a password **you know** plus a device **you own**. A stolen password alone is not enough to sign in.
- Protect the root account at the very least, and ideally every IAM user.

| MFA device | Example | Notes |
| --- | --- | --- |
| Virtual MFA device | Google Authenticator, Authy | An app on your phone. One app can hold many accounts and users |
| U2F security key | YubiKey (Yubico, third party) | A physical key. One key works for several root and IAM users |
| Hardware key fob | Gemalto (third party) | A dedicated token |
| Key fob for AWS GovCloud (US) | SurePassID (third party) | For the US government cloud |

### Hands on: MFA on the root user

1. Open security credentials and choose to assign an MFA device.
2. Name it and pick the type (authenticator app, security key or hardware TOTP token).
3. Scan the QR code with the app, then enter **two consecutive codes** to prove it is set up correctly.
4. The next sign-in asks for a code after the password.

- Up to 8 MFA devices can be registered.
- Losing the device can lock you out of the account. Do not enable MFA on a device you might lose.

**Interview line:** "I enforce a password policy and turn on MFA, always for root and ideally for every user, so a leaked password alone cannot open the account."

## Access keys, CLI and SDK

### Three ways to access AWS

| Way | What it is | Protected by |
| --- | --- | --- |
| Management Console | Web interface | Username, password, MFA |
| CLI (command line interface) | `aws ...` commands in your shell | Access keys |
| SDK (software development kit) | Libraries called from your application code | Access keys |

### Access keys

- Generated in the console. Each user manages their own.
- The **access key ID** is like a username and the **secret access key** is like a password. Never share either.
- The secret is shown only when the key is created.
- When you create a key, the console suggests alternatives such as CloudShell, or CLI v2 with IAM Identity Center.

### CLI and SDK

- The CLI calls the public APIs of AWS services, so you can script and automate tasks. It is open source.
- SDKs are language specific (JavaScript, Python, PHP, .NET, Ruby, Java, Go, Node.js, C++). There are also mobile SDKs (Android, iOS) and IoT device SDKs.
- The AWS CLI is itself built on the Python SDK, **Boto**.

### Installing CLI version 2

| System | How |
| --- | --- |
| Windows | Download and run the MSI installer. Run it again to upgrade |
| macOS | Download and run the PKG installer |
| Linux | Download the zip, unzip it, run the installer with `sudo` |

```bash
# Linux (x86_64)
curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "awscliv2.zip"
unzip awscliv2.zip
sudo ./aws/install
```

Check the install on any system with `aws --version`.

### Configure and use

```bash
aws configure          # access key ID, secret access key, default region, output format
aws iam list-users
```

- Pick a region close to you as the default, for example `eu-west-1`.
- The CLI has **exactly the same permissions** as the console. Remove the user from the admin group and `aws iam list-users` is denied too. Remember to add the user back.

### CloudShell

- A free terminal in the browser, opened from the icon at the top right of the console. The CLI is already installed.
- It uses the credentials of whoever is signed in to the console, so no access keys to configure.
- The default region is the one selected in the console. Override it with `--region`.
- Files you create persist across restarts, and you can upload and download files.
- You can change font size and theme, open tabs and split the screen.
- It is available only in some regions. A local terminal works just as well.

**Interview line:** "People use the console, scripts use the CLI and applications use an SDK. The CLI and SDK authenticate with access keys, which I treat like passwords, and they carry the same permissions as the user."

## IAM roles

- Some AWS services need to perform actions in your account, so they need permissions.
- A **role** is like a user, but meant to be used by **AWS services**, not people.
- Example: an EC2 instance (a virtual server) that needs to read from AWS uses its IAM role. The call succeeds if the role's permissions allow it.
- Common roles: EC2 instance roles, Lambda function roles and CloudFormation roles.

### Hands on: a role for EC2

1. Choose Roles, then create a role for an **AWS service** (the type to know for the exam).
2. Choose EC2 as the service and use case.
3. Attach a policy, here IAMReadOnlyAccess.
4. Name it (`DemoRoleForEC2`) and check the **trusted entity**: the EC2 service, which is allowed to assume the role.

**Interview line:** "I give AWS services their permissions through roles, not by putting access keys on the server."

## Security tools and best practices

### Auditing tools

| Tool | Level | What it shows | Use it to |
| --- | --- | --- | --- |
| Credentials report | Account | A CSV of all users: passwords (enabled, last used, last changed, next rotation), MFA, access keys and certificates | Find users who need attention |
| Access Advisor | User | Services the user is permitted to use, when each was last accessed and which policy granted it | Remove unused permissions (least privilege) |

### Best practices

- Use the root account only for account setup.
- One physical person, one IAM user. Create a user for someone else instead of lending yours.
- Manage permissions through groups.
- Set a strong password policy and enforce MFA.
- Use roles to give AWS services permissions, including EC2 instances.
- Use access keys for the CLI and SDK, and keep them secret.
- Audit with the credentials report and Access Advisor.
- Never share IAM users or access keys.

**Interview line:** "I audit with the credentials report across the account and Access Advisor per user, then trim permissions that are not being used."

## Summary

| Term | One line |
| --- | --- |
| User | A real person, with a console password |
| Group | A collection of users only |
| Policy | A JSON document of permissions for users, groups or roles |
| Role | An identity for AWS services such as EC2 |
| MFA and password policy | Protect sign-in |
| CLI and SDK | Use AWS from a shell or from code |
| Access keys | Credentials for the CLI and SDK |
| Credentials report and Access Advisor | Audit IAM |

## Interview Q&A

| Question | Short answer |
| --- | --- |
| Is IAM regional or global? | Global. Users are available in every region. |
| When do you use the root account? | Only to set up the account. Daily work uses IAM users. |
| Can a group contain another group? | No, only users. |
| How does a user get permissions? | From their groups, from policies attached directly and from inline policies, all combined. |
| What are the main parts of a policy statement? | Effect, Action and Resource, plus Principal in some policy types and an optional Condition. |
| What is least privilege? | Granting only the permissions the job needs. |
| What is MFA? | A password you know plus a device you own. |
| Which MFA devices does AWS support? | Virtual app, U2F security key, hardware key fob, and a separate fob for GovCloud. |
| What are the three ways to access AWS? | Management Console, CLI and SDK. |
| Console password vs access keys? | The password signs in to the web console. Access keys authenticate the CLI and SDK. |
| Does the CLI have different permissions from the console? | No, they are the same for the same user. |
| What is CloudShell? | A free browser terminal with the CLI installed, using your signed-in credentials. |
| User vs role? | A user is for a person. A role is assumed, for example by an AWS service such as EC2. |
| How does an EC2 instance call AWS services? | Through an IAM role attached to it. |
| Credentials report vs Access Advisor? | The report covers every user's credentials. Access Advisor shows one user's service permissions and last access. |

## Notes

- Lesson 12 was not among the transcripts.
- Corrected from the captions' speech recognition, mainly "principle" to `Principal` and the CloudShell lesson, where several words were garbled.
- Lesson 11 says a denied CLI call returns no response. Expect an `AccessDenied` error message.
- Added beyond the lessons:
  - `Principal` appears only in some policy types (such as resource-based ones), not in policies attached to users or groups.
  - Inline policies can also belong to groups and roles.
  - The Linux install commands are from the AWS documentation. The lesson runs them without reading them out.
  - CloudShell storage is kept per region, is limited to 1 GB and is deleted after a long period without use.
