# Bonus traces: the full agent with four tools

Model: `qwen3:14b` (Ollama), embeddings: `nomic-embed-text`, vector DB: Chroma (cosine).

| Needs | Question | Tools called |
|---|---|---|
| Status (bonus 3) | Is Discord having any outages right now? | `get_discord_status({})` |
| Images (bonus 1) | Show me a screenshot of where to set up URL Mappings in the Developer Portal. | `search_discord_images({"query": "URL Mappings settings in the Developer Portal"})`<br>`search_discord_docs({"query": "URL Mappings settings in the Developer Portal"})` |
| Docs + status | Is the Discord API working right now, and which OAuth2 scopes does the first Activity tutorial use? | `get_discord_status({"timezone": "UTC"})`<br>`search_discord_docs({"query": "first Activity tutorial OAuth2 scopes"})` |

## 1. [Status (bonus 3)] Is Discord having any outages right now?

**Tool calls:**

- `get_discord_status` with arguments `{}`

<details><summary>Result of get_discord_status</summary>

```text
Overall: All Systems Operational (updated 2026-12-10T08:53:14.757-08:00)
Components with problems:
- none, all operational
Open incidents:
- none
Source: https://discordstatus.com
```
</details>


**Final answer:**

Discord is currently operational with no outages, issues, or incidents reported. All systems are functioning normally.

Source: https://discordstatus.com

## 2. [Images (bonus 1)] Show me a screenshot of where to set up URL Mappings in the Developer Portal.

**Tool calls:**

- `search_discord_images` with arguments `{"query": "URL Mappings settings in the Developer Portal"}`
- `search_discord_docs` with arguments `{"query": "URL Mappings settings in the Developer Portal"}`

<details><summary>Result of search_discord_images</summary>

```text
Image: https://raw.githubusercontent.com/discord/discord-api-docs/main/images/activities/url-mapping-do.png
Caption: url-mapping-do.png
From: https://discord.com/developers/docs/activities/development-guides/local-development (section: Run Your Application Locally > URL Mapping, distance 0.262)

Image: https://raw.githubusercontent.com/discord/discord-api-docs/main/images/activities/url-mapping-dont.png
Caption: url-mapping-dont.png
From: https://discord.com/developers/docs/activities/development-guides/local-development (section: Run Your Application Locally > URL Mapping, distance 0.264)

Image: https://raw.githubusercontent.com/discord/discord-api-docs/main/images/tutorials/linked-roles-register.png
Caption: Register Metadata Schema
From: https://discord.com/developers/docs/tutorials/configuring-app-metadata-for-linked-roles (section: Registering your metadata schema, distance 0.308)
```
</details>


<details><summary>Result of search_discord_docs</summary>

```text
Source: https://discord.com/developers/docs/activities/development-guides/local-development (section: Run Your Application Locally > URL Mapping, distance 0.243)
Document: Local Development
Section: Run Your Application Locally > URL Mapping

| ✅ DO                                                        | ❌ DON'T                                                         |
|--------------------------------------------------------------|------------------------------------------------------------------|
| Requests mapped correctly                                    | Requests to /foo/bar will incorrectly be sent to `foo.com`       |
| [Image: url-mapping-do.png] | [Image: url-mapping-dont.png] |

#### Exceptions

The aforementioned "sandbox" is enforced by a Content Security Policy (CSP). We have some notable exceptions to our CSP, meaning application clients may make requests to these URLs without hitting the proxy and therefore without establishing mappings. Notable exceptions include:

- `https://discord.com/api/`
- `https://canary.discord.com/api/`
- `https://ptb.discord.com/api/`
- `https://cdn.discordapp.com/attachments/`
- `https://cdn.discordapp.com/avatars/`
- `https://cdn.discordapp.com/icons/`
- `https://media.discordapp.net/attachments/`
- `https://media.discordapp.net/avatars/`
- `https://media.discordapp.net/icons/`

---

Source: https://discord.com/developers/docs/activities/development-guides/local-development (section: Run Your Application Locally > URL Mapping, distance 0.256)
Document: Local Development
Section: Run Your Application Locally > URL Mapping

### URL Mapping

Activities in Discord are "sandboxed" via a Discord proxy. This is done to hide the users' IP addresses, your application's IP addresses, and to block URLs from known malicious endpoints. As an application owner, you can configure the proxy to allow network requests to external endpoints.

Because your application is "sandboxed", it will be unable to make network requests to external URLs. Let's say you want request `https://some-api.com`. To enable reaching this url from inside your application, you will create a new url mapping, with the `PREFIX` set to
`/api` and `TARGET` set to `some-api.com`. Now you can make requests to `/api` from inside of your application, which will be forwarded, via Discord's proxy to `some-api.com`.

#### How to set a URL Mapping

To add or modify your application's URL mappings, click on Activities -> URL Mappings and set the prefix and target values for each mapping as needed.

[Image: Configuring your URL Mapping]

#### Prefix/Target formatting rules

- URL mappings can utilize any url protocol, (https, wss, ftp, etc...), which is why the URL target should not include a protocol. For example, for a URL target, do not put `https://your-url.com`, instead, omit `https://` and use `your-url.com`.
- Parameter matching can be used to help map external domain urls. For example, if an external url has many subdomains, such as `foo.google.com`, `bar.google.com`, then you could use the following mapping:
| PREFIX                | TARGET                   |
|-----------------------|--------------------------|
| `/google/{subdomain}` | `{subdomain}.google.com` |
- Targets must point to a directory; setting a target to a file (e.g. `example.com/index.html`) is unsupported and may lead to unexpected behavior.
- Because of how URL globbing works, if you have multiple prefix urls with the same initial path, you must place the shortest of the prefix paths last in order for each url mapping to be reachable. For example, if you have `/foo` and `/foo/bar`, you must place the url `/foo/bar` before `/foo` or else the mapping for `/foo/bar` will never be reached.

---

Source: https://discord.com/developers/docs/activities/building-an-activity (section: Step 4: Running your app in Discord > Set up your Activity URL Mapping, distance 0.263)
Document: Building Your First Activity in Discord
Section: Step 4: Running your app in Discord > Set up your Activity URL Mapping

### Set up your Activity URL Mapping

Because Activities are in a sandbox environment and go through the Discord proxy, you'll need to add a public URL mapping to serve your application and make external requests in your Activity. Since we're developing locally, we'll use the public endpoint we just set up.

Back in your app's settings, click on the **URL Mappings** page under **Activities** on the left-hand sidebar. Enter the URL you generated from `cloudflared` in the previous step.

[Image: Configuring your URL Mapping]

| PREFIX | TARGET                                  |
|--------|-----------------------------------------|
| `/`    | `funky-jogging-bunny.trycloudflare.com` |

Read details about URL Mapping in the development guide.

---

Source: https://discord.com/developers/docs/activities/development-guides (section: Layout, distance 0.281)
Document: Activity Development Guides Index
Section: Layout

## Layout

**Application Orientation**

Configure and subscribe to changes in application orientation.

**Application Layout Mode**

Subscribe to layout mode changes to update your application's user interface.

---

Source: https://discord.com/developers/docs/tutorials/configuring-app-metadata-for-linked-roles (section: Creating an app > Installing your app, distance 0.289)
Document: Configuring App Metadata for Linked Roles
Section: Creating an app > Installing your app

### Installing your app

Copy the **Generated URL** from above, and paste it into your browser. You’ll be guided through the installation flow, where you should make sure you’re installing the app on a server where you can develop and test.

After installing your app, you can head over to your server and see that it has joined ✨
```
</details>


**Final answer:**

Here's how to set up URL Mappings in the Developer Portal:

1. Go to your application's settings.
2. Click on the **URL Mappings** page under **Activities** on the left-hand sidebar.
3. Enter the URL you want to map, specifying the **PREFIX** and **TARGET** values as needed.

For example, if you want to map requests to `https://some-api.com`, you would set the **PREFIX** to `/api` and the **TARGET** to `some-api.com`.

Here is a screenshot of where to set up URL Mappings in the Developer Portal:
![Configuring your URL Mapping](https://raw.githubusercontent.com/discord/discord-api-docs/main/images/activities/url-mapping-do.png)

Sources:
- https://discord.com/developers/docs/activities/development-guides/local-development
- https://discord.com/developers/docs/activities/building-an-activity

## 3. [Docs + status] Is the Discord API working right now, and which OAuth2 scopes does the first Activity tutorial use?

**Tool calls:**

- `get_discord_status` with arguments `{"timezone": "UTC"}`
- `search_discord_docs` with arguments `{"query": "first Activity tutorial OAuth2 scopes"}`

<details><summary>Result of get_discord_status</summary>

```text
Overall: All Systems Operational (updated 2026-12-10T08:53:14.757-08:00)
Components with problems:
- none, all operational
Open incidents:
- none
Source: https://discordstatus.com
```
</details>


<details><summary>Result of search_discord_docs</summary>

```text
Source: https://discord.com/developers/docs/tutorials/configuring-app-metadata-for-linked-roles (section: Creating an app > Adding scopes, distance 0.237)
Document: Configuring App Metadata for Linked Roles
Section: Creating an app > Adding scopes

### Adding scopes

Apps need approval from installing users to perform actions inside of Discord. So before installing your app, let's add some scopes to request during installation.

- Click on OAuth2 in the left sidebar, then `URL generator`
- Check the `bot` scope
- After the scope is selected, you should see a **Generated URL** which can be used to install your app

See a list of all OAuth2 scopes, or read more on user permissions in the documentation.

---

Source: https://discord.com/developers/docs/activities/building-an-activity (section: Step 2: Creating an app > Add a Redirect URI, distance 0.263)
Document: Building Your First Activity in Discord
Section: Step 2: Creating an app > Add a Redirect URI

### Add a Redirect URI

Next, we'll add a Redirect URI, which is where a user is typically redirected to after authorizing with your app when going through the standard OAuth flow. While setting up a Redirect URI is required, the Embedded App SDK automatically handles redirecting users back to your Activity when the RPC `authorize` command is called.

You can learn more about the OAuth flow and redirect URIs in the OAuth2 documentation, but since we're only authorizing in an Activity, we'll just use a placeholder value (`https://127.0.0.1`) and let the Embedded App SDK handle the rest.

Click on **OAuth2** in your app's settings. Under **Redirects**, enter `https://127.0.0.1` as a placeholder value then click **Save Changes**.

[Image: Redirect URI in Activity Settings]

---

Source: https://discord.com/developers/docs/activities/building-an-activity (section: Step 2: Creating an app > Fetch Your OAuth2 Credentials, distance 0.264)
Document: Building Your First Activity in Discord
Section: Step 2: Creating an app > Fetch Your OAuth2 Credentials

### Fetch Your OAuth2 Credentials

To use information related to a user (like their username) or a server (like the server's avatar), your app must be granted specific OAuth **scopes**.

For our sample app, we'll be requesting three scopes: `identify` to access basic information about a user, `guilds` to access basic information about the servers a user is in, and `applications.commands` to install commands. We'll request these later on in the guide, but a full list of scopes you can request is in the OAuth2 documentation.

When requesting scopes later on, you'll need to pass your app's OAuth2 identifiers. For now, we'll copy these identifiers into your project's environment file.

In the root of your project, there is an `example.env` file. From the root of your project, run the following to copy it into a new `.env` file:

```
cp example.env .env
```

**Secure Your Secrets**

Your `DISCORD_CLIENT_SECRET` and `DISCORD_BOT_TOKEN` are *highly* sensitive secrets. Never share either secrets or check them into any kind of version control.

Back in your app's settings, click on **OAuth2**:
1. **Client ID**: Copy the value for Client ID and add it to your `.env` file as **`VITE_CLIENT_ID`**. This is the public ID that Discord associates with your app, and is almost always the same as your App ID.
2. **Client Secret**: Copy the value for Client Secret and add it to your `.env` as **`DISCORD_CLIENT_SECRET`**. This is a private, sensitive identifier that your app will use to grant an OAuth2 `access_token`, and should never be shared or checked into version control.

**Why is there a VITE_ prefix before our Client ID?**

Prefixing the `CLIENT_ID` environment variable with `VITE_` makes it accessible to our client-side code. This security measure ensures that only the variables you intend to be accessible in the browser are available, and all other environment variables remain private. You can read details in the Vite documentation.

**Step 2 Checkpoint**

By the end of Step 2, make sure you have:
- Set up a placeholder Redirect URI
- Added your app's Client ID and Client Secret to your project's `.env` file.

---

Source: https://discord.com/developers/docs/activities/development-guides (section: User Actions, distance 0.293)
Document: Activity Development Guides Index
Section: User Actions

## User Actions

**Open External Link**

Open an external link from within your app.

**Open Invite Dialog**

Open the Application Channel Invite dialog within Discord.

**Open Share Moment Dialog**

Open a dialog to share media from your application to a channel, DM, or GDM.

**Setting Up an Entry Point Command**

Configure a command that allows users to open your Activity from the App Launcher.

**Encourage Hardware Acceleration**

Open a dialog to enable hardware acceleration for compute-intensive applications.

---

Source: https://discord.com/developers/docs/activities/building-an-activity (section: Overview, distance 0.294)
Document: Building Your First Activity in Discord
Section: Overview

Activities are web-based games and apps that can be run within Discord. Activities are embedded in iframes within the Discord client, and can be launched from the App Launcher or when responding to interactions.

If this is your first time learning about Activities, check out the Activities Overview for more information and a collection of more advanced sample projects.
```
</details>


**Final answer:**

The Discord API is currently working, as reported by Discord's status page.

The first Activity tutorial uses the following OAuth2 scopes:
- `identify` (to access basic information about a user)
- `guilds` (to access basic information about the servers a user is in)
- `applications.commands` (to install commands)

Sources:
- https://discordstatus.com
- https://discord.com/developers/docs/tutorials/configuring-app-metadata-for-linked-roles
- https://discord.com/developers/docs/activities/building-an-activity