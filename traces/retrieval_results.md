# Deliverable 5: Sample questions and retrieved context

Vector DB: Chroma, cosine distance (lower = closer). Embeddings: nomic-embed-text. k = 5.


## [Docs only] My embedded web app inside Discord gets blocked by the browser's Content Security Policy whenever it tries to fetch data from my external backend API. Why is this happening and how do I fix it?

**1. distance 0.204**: `developers/activities/building-an-activity.mdx` | Step 5: Authorizing & authenticating users > Calling external resources from your activity

<details><summary>Chunk text</summary>

```text
Document: Building Your First Activity in Discord
Section: Step 5: Authorizing & authenticating users > Calling external resources from your activity

### Calling external resources from your activity

Before we call your backend activity server, we need to be aware of the Discord proxy and understand how to avoid any Content Security Policy (CSP) issues.

Learn more about this topic in the guides for Constructing a Full URL and Using External Resources.
```
</details>

**2. distance 0.226**: `developers/activities/development-guides/user-actions.mdx` | Open External Link

<details><summary>Chunk text</summary>

```text
Document: User Actions
Section: Open External Link

## Open External Link

Since Activities are sandboxed, your app will need to perform a command in order for users to launch any external links. Users will be prompted inside Discord whether or not they want to open the external link.

#### Usage

```javascript
import {DiscordSDK} from '@discord/embedded-app-sdk';
const discordSdk = new DiscordSDK(clientId);
await discordSdk.ready();
// Once the sdk has established the connection with the discord client, external
// links can be launched
discordSdk.commands.openExternalLink({
  url: 'https://google.com',
});
```

#### User Experience

[Image: external-link-modal]

Users will see a modal inside the Discord app notifying them whether or not they want to proceed. By clicking **_Trust this Domain_**, users will not see a modal for that specific domain again.
```
</details>

**3. distance 0.231**: `developers/activities/development-guides/networking.mdx` | Using External Resources

<details><summary>Chunk text</summary>

```text
Document: Networking
Section: Using External Resources

## Using External Resources

Activities in Discord are "sandboxed" via a Discord proxy. This is done to hide the users' IP addresses as well as block URLs from known malicious endpoints. To achieve this, the Discord Developer Portal has a section for configuring URL Mappings for your application.

One edge-case of URL mappings is that third-party NPM modules or other resources may reference external (non-sandboxed) urls.

For example, if your application has an npm module that attempts to make an http request to https://foo.library.com, the request will fail with a `blocked:csp` error.

To get around this limitation there are several options to consider:

- Fork the library (to use mapped urls)
- Utilize a post-install utility such as patch-package
- Use our Embedded App SDK's `patchUrlMappings` API

In the above scenario, we recommend using the `patchUrlMappings` API, as it will allow a smooth transition from the non-sandboxed dev environment to the production environment.

This method call takes an array of "mappings" which will transform any external network requests to the mappings you've defined.

See the example below:

- In this example, imagine you have a third-party library which makes an HTTP request to foo.com
- In the developer portal, create a mapping like this: `/foo` -> `foo.com`
- Then in your code, when initializing the SDK, you will make a function call.

```javascript
import {patchUrlMappings} from '@discord/embedded-app-sdk';
const isProd = process.env.NODE_ENV === 'production'; // Actual dev/prod env check may vary for you

async function setupApp() {
  if (isProd) {
    patchUrlMappings([{prefix: '/foo', target: 'foo.com'}]);
  }
  // start app initialization after this....
}
```

Note: `patchUrlMappings` is modifying your browser's `fetch`, `WebSocket`, and `XMLHttpRequest.prototype.open` global variables. Depending on the library, you may see side effects from using this helper function. It should be used only when necessary.
```
</details>

**4. distance 0.246**: `developers/activities/how-activities-work.mdx` | Overview

<details><summary>Chunk text</summary>

```text
Document: How Activities Work
Section: Overview

Activities are web applications that run in an iframe within Discord on desktop, mobile and web. In order to achieve this, we use the `postMessage` protocol to enable secure communication between your application and Discord.

The Embedded App SDK simplifies this process by managing the `postMessage` protocol on your behalf. For details on available commands and their usage, consult the SDK Reference. Our Sample Projects provide practical examples of how to implement these features.
```
</details>

**5. distance 0.246**: `developers/activities/building-an-activity.mdx` | Step 5: Authorizing & authenticating users > Calling your backend server from your client

<details><summary>Chunk text</summary>

```text
Document: Building Your First Activity in Discord
Section: Step 5: Authorizing & authenticating users > Calling your backend server from your client

Access tokens and refresh tokens are powerful, and should be treated similarly to passwords or other highly-sensitive data. Store both types of tokens securely and in an encrypted manner.

**Step 5 Checkpoint**

By the end of Step 5, make sure you have:
- Updated your `client/main.js` to call the backend to support user authorization and authentication
- Been able to successfully complete the authorization flow for your app when opening your Activity
```
</details>


## [Docs only] What is the Gateway Close Event code for Invalid Shard, and can you reconnect?

**1. distance 0.350**: `developers/activities/development-guides/multiplayer-experience.mdx` | Preventing unwanted activity sessions > Validating Proxy Request Headers

<details><summary>Chunk text</summary>

```text
Document: Multiplayer Experience
Section: Preventing unwanted activity sessions > Validating Proxy Request Headers

```py
import json
import base64
import time
from nacl.signing import VerifyKey
from nacl.exceptions import BadSignatureError

# Your public key can be found on your application in the Developer Portal
PUBLIC_KEY = 'APPLICATION_PUBLIC_KEY'

verify_key = VerifyKey(bytes.fromhex(PUBLIC_KEY))

signature = request.headers["X-Signature-Ed25519"]
timestamp = request.headers["X-Signature-Timestamp"]
payload = request.headers["X-Discord-Proxy-Payload"]

# Decode the base64 payload
payload_bytes = base64.b64decode(payload)
payload_string = payload_bytes.decode('utf-8')
payload_data = json.loads(payload_string)

# Verify timestamp matches payload
if str(payload_data['created_at']) != timestamp:
    abort(401, 'invalid request timestamp')

# Check if token has expired
if payload_data['expires_at'] < int(time.time()):
    abort(401, 'expired proxy token')

try:
    verify_key.verify(payload_bytes, bytes.fromhex(signature))
except BadSignatureError:
    abort(401, 'invalid request signature')
```

Proxy authentication is entirely optional and provided as an additional security layer for apps that choose to implement it.

In the below flow diagram, we show how the server can deliver the activity website, only for valid users in a valid activity instance:

[Image: activity-instance-validation]
```
</details>

**2. distance 0.363**: `developers/activities/development-guides/networking.mdx` | Security Considerations

<details><summary>Chunk text</summary>

```text
Document: Networking
Section: Security Considerations

## Security Considerations

#### Trusting Client Data

Do not trust data coming from the Discord client as truth. It's fine to use this data in your application locally, but assume any data coming from the Discord Client could be falsified. That includes data about the current user, their nitro status, their current channel, etc. If you need this information in a trusted manner, contact Discord API directly from your application's server, with the user token you received from completing the OAuth2 flow.

Furthermore, data coming from the Discord client is not sanitized beforehand.  Things like usernames and channel names are arbitrary user input.  Make sure to sanitize these strings or use `.textContent` (for example) to display them safely in your UI.

#### Using Cookies

To set a cookie for your activity to use in network requests through the proxy, make sure the cookie's domain matches your app's full `{clientId}.discordsays.com` domain. You will also need to explicitly set `SameSite=None Partitioned` on the cookie. `SameSite=None` is needed as browsers refuse to store or send cookies with higher restriction levels for any navigation within an iframe. `Partitioned` then limits the use of that cookie to only Discord's iframes.

Rest assured: other activities will not be able to make requests with your activity's cookie, thanks to the Content Security Policy (CSP) limiting requests only to your own app's proxy.
```
</details>

**3. distance 0.363**: `developers/tutorials/hosting-on-cloudflare-workers.mdx` | Code deep dive

<details><summary>Chunk text</summary>

```text
Document: Hosting a Reddit API Discord app on Cloudflare Workers
Section: Code deep dive

## Code deep dive

Most of the interesting code in this app lives in `src/server.js`. Cloudflare Workers require exposing a `fetch` function, which is called as the entry point for each request. This code will largely do two things for us: validate the request is valid and actually came from Discord, and hand the request over to a router to help give us a little more control over execution.

```js
export default {
  /**
   * Every request to a worker will start in the `fetch` method.
   * Verify the signature with the request, and dispatch to the router.
   * @param {*} request A Fetch Request object
   * @param {*} env A map of key/value pairs with env vars and secrets from the cloudflare env.
   * @returns
   */
  async fetch(request, env) {
    if (request.method === 'POST') {
      // Using the incoming headers, verify this request actually came from discord.
      const signature = request.headers.get('x-signature-ed25519');
      const timestamp = request.headers.get('x-signature-timestamp');
      const body = await request.clone().arrayBuffer();
      const isValidRequest = verifyKey(
        body,
        signature,
        timestamp,
        env.DISCORD_PUBLIC_KEY
      );
      if (!isValidRequest) {
        console.error('Invalid Request');
        return new Response('Bad request signature.', { status: 401 });
      }
    }

    // Dispatch the request to the appropriate route
    return router.handle(request, env);
  },
};
```

All of the API calls from Discord in this example will be POSTed to `/`. From here, we will use the `discord-interactions` npm module to help us interpret the event, and to send results.
```
</details>

**4. distance 0.371**: `developers/activities/development-guides/multiplayer-experience.mdx` | Preventing unwanted activity sessions

<details><summary>Chunk text</summary>

```text
Document: Multiplayer Experience
Section: Preventing unwanted activity sessions

## Preventing unwanted activity sessions

Activities are surfaced through iframes in the Discord app. The activity website itself is publicly reachable at `<application_id>.discordsays.com`. Activities will expect to be able to communicate with Discord's web or mobile client via the Discord SDK's RPC protocol. If a user loads the activity's website in a normal browser, the Discord RPC server will not be present, and the activity will likely fail in some way.

It is theoretically possible for a malicious client to mock Discord's RPC protocol or load one activity website when launching another. Because the activity is loaded inside Discord, the RPC protocol is active, and the activity is none the wiser.
```
</details>

**5. distance 0.371**: `developers/tutorials/hosting-on-cloudflare-workers.mdx` | Features and technologies used

<details><summary>Chunk text</summary>

```text
Document: Hosting a Reddit API Discord app on Cloudflare Workers
Section: Features and technologies used

### Features and technologies used

- Discord Interactions API (specifically slash commands)
- Cloudflare Workers for hosting
- Reddit API to send messages back to the user
```
</details>


## [Time only] What's today's date?

**1. distance 0.419**: `developers/tutorials/developing-a-user-installable-app.mdx` | Next Steps

<details><summary>Chunk text</summary>

```text
Document: Developing A User-Installable App
Section: Next Steps

## Next Steps

*Yay~!* At this point, you have an app that supports both installation contexts and understand the basics of using metadata to support different contexts. Now you can go explore the documentation for details, or play with the sample app to develop more complex features.

**Interactions documentation**

Explore the Interactions documentation to learn more about receiving and responding to commands and message components

**Github repository**

GitHub repository with sample project
```
</details>

**2. distance 0.419**: `developers/activities/development-guides.mdx` | Layout

<details><summary>Chunk text</summary>

```text
Document: Activity Development Guides Index
Section: Layout

## Layout

**Application Orientation**

Configure and subscribe to changes in application orientation.

**Application Layout Mode**

Subscribe to layout mode changes to update your application's user interface.
```
</details>

**3. distance 0.422**: `developers/activities/development-guides/mobile.mdx` | Supported Platforms: Web, iOS, Android

<details><summary>Chunk text</summary>

```text
Document: Mobile
Section: Supported Platforms: Web, iOS, Android

## Supported Platforms: Web, iOS, Android

By default, your Activity will be launchable on web/desktop. To enable or disable support for Web/iOS/Android, do the following:

- Visit the developer portal
- Select your application
- Select Activities -> Settings in the left-side of the developer portal
- From check the appropriate checkboxes in the developer portal, and save your changes

[Image: supported-platforms]
```
</details>

**4. distance 0.423**: `developers/tutorials/using-community-invites.mdx` | Resources

<details><summary>Chunk text</summary>

```text
Document: Using Community Invites
Section: Resources

## Resources

For complete API reference details, check out the invite and channel API documentation.

**Invites**

Complete API reference for invite objects, endpoints, and parameters

**Create Channel Invite**

Detailed documentation for the create invite endpoint
```
</details>

**5. distance 0.430**: `developers/tutorials/using-community-invites.mdx` | Understanding Community Invites Features

<details><summary>Chunk text</summary>

```text
Document: Using Community Invites
Section: Understanding Community Invites Features

## Understanding Community Invites Features

Community invites extend Discord's existing invite system with two powerful features designed for game integrations:
```
</details>


## [Both tools] What are Linked Roles in Discord?

**1. distance 0.129**: `developers/tutorials/configuring-app-metadata-for-linked-roles.mdx` | Overview

<details><summary>Chunk text</summary>

```text
Document: Configuring App Metadata for Linked Roles
Section: Overview

Linked roles are a type of role in Discord that requires a user to connect to 3rd-party services and meet defined criteria. A role's criteria could just include the user connecting to that service, but it's often more narrow—like having a verified account, having certain stats, or having more than a certain number of followers.

Apps can define their own role connection metadata, which admins can use to configure linked roles in servers where that app is installed. Apps must also set up an OAuth2 flow to allow users to authenticate and grant the required `role_connections.write` scope.

This tutorial walks through building a Discord app in JavaScript with linked roles support.

All of the sample code used in this tutorial can be found in the `linked-roles-sample` GitHub repo
```
</details>

**2. distance 0.236**: `developers/tutorials/configuring-app-metadata-for-linked-roles.mdx` | Trying it out > Acquiring the role

<details><summary>Chunk text</summary>

```text
Document: Configuring App Metadata for Linked Roles
Section: Trying it out > Acquiring the role

### Acquiring the role

To acquire your newly created role, click the server name in the upper left corner of the screen, and select `Linked Roles`. Click on your role, and it will present the opportunity to connect your account.

When you connect your account, one of the scopes requested in the OAuth flow is `role_connections.write`, which is required for an app to update a user's role connection information.

[Image: Connect accounts]

Click on the linked role criteria. This should lead to the Discord OAuth2 consent screen. Click `Authorize`, and then return to Discord.

[Image: Consent Dialog]

After returning to Discord, you should see your account granted the linked role.

[Image: Connected]

Finally, create a new private channel, and add the new linked role.
```
</details>

**3. distance 0.243**: `developers/tutorials/configuring-app-metadata-for-linked-roles.mdx` | Trying it out

<details><summary>Chunk text</summary>

```text
Document: Configuring App Metadata for Linked Roles
Section: Trying it out

## Trying it out

Now that you've built your app, let's give it a try both from the server owner and the user's perspective.
```
</details>

**4. distance 0.249**: `developers/tutorials/configuring-app-metadata-for-linked-roles.mdx` | Trying it out > Creating the linked role

<details><summary>Chunk text</summary>

```text
Document: Configuring App Metadata for Linked Roles
Section: Trying it out > Creating the linked role

### Creating the linked role

To try out the app, we'll create a linked role in a server where you have admin permissions. Open up the **Server Settings**, select **Roles**, and click on `Create Role`.

Give the role a name, save it, then click on `Links`. Click the `Add requirement` button, and you should see your bot in the list of available Apps. Click on it, and you will see a setup screen where you can configure specific criteria for your role.

[Image: Verification Setup]
```
</details>

**5. distance 0.255**: `developers/tutorials/using-community-invites.mdx` | Understanding Community Invites Features > Role Assignment

<details><summary>Chunk text</summary>

```text
Document: Using Community Invites
Section: Understanding Community Invites Features > Role Assignment

### Role Assignment

When using the API, the `role_ids` parameter lets you specify one or more Discord roles that will be automatically assigned when a player accepts the invite. No manual role management needed.

**Example use cases:**

- Giving roles to supporters
- Giving roles related to characters or achievements from your game
- Giving roles that have permissions to access channels

Once a user accepts an invite and receives the roles, those roles remain even after the invite expires or is deleted. You'll need to remove roles manually (via a bot or Discord's interface).
```
</details>


## [Both tools] Give me the .env variables needed for that tutorial, with a comment header containing today's date.

**1. distance 0.300**: `developers/tutorials/developing-a-user-installable-app.mdx` | Next Steps

<details><summary>Chunk text</summary>

```text
Document: Developing A User-Installable App
Section: Next Steps

## Next Steps

*Yay~!* At this point, you have an app that supports both installation contexts and understand the basics of using metadata to support different contexts. Now you can go explore the documentation for details, or play with the sample app to develop more complex features.

**Interactions documentation**

Explore the Interactions documentation to learn more about receiving and responding to commands and message components

**Github repository**

GitHub repository with sample project
```
</details>

**2. distance 0.310**: `developers/activities/overview.mdx` | Sample Projects

<details><summary>Chunk text</summary>

```text
Document: Activities Overview
Section: Sample Projects

## Sample Projects

Use the sample projects we've built to help you get started building quickly and learn from common development patterns.

You can also find a list of community-maintained samples on GitHub, which includes more framework-specific examples.

**Discord Activity Starter**

This TypeScript starter template is perfect for getting your own Activity up and running quickly.

**Embedded App SDK Playground**

This reference example implements the commands and events available to you within the Embedded App SDK.

**Nested Framework App**

This reference example demonstrates an Activity using a nested framework like a game engine.
```
</details>

**3. distance 0.311**: `developers/tutorials/developing-a-user-installable-app.mdx` | Step 0: Project Setup

<details><summary>Chunk text</summary>

```text
Document: Developing A User-Installable App
Section: Step 0: Project Setup

## Step 0: Project Setup

Before we dig in, you'll need the project code from the sample app repository.

**Project structure**

```
├── .env.sample -> sample .env file
├── app.js      -> main entrypoint for the app
├── commands.js -> slash command payloads + helpers
├── game.js     -> logic specific to the fake game
├── utils.js    -> utility functions and enums
├── package.json
├── README.md
└── .gitignore
```

We'll be developing our app locally with a little help from ngrok, but you can use your preferred development environment.

If you don't have NodeJS installed, install that first.

Now, clone the project code to your machine using the command line:

```
git clone https://github.com/discord/user-install-example.git
```

Then navigate to the directory and install the project's dependencies:

```
# navigate to directory
cd user-install-example

# install dependencies
npm install
```

With that out of the way, open your new project in the code editor of your choice, then we'll move ahead to setting up your Discord app.
```
</details>

**4. distance 0.314**: `developers/tutorials/using-community-invites.mdx` | Resources

<details><summary>Chunk text</summary>

```text
Document: Using Community Invites
Section: Resources

## Resources

For complete API reference details, check out the invite and channel API documentation.

**Invites**

Complete API reference for invite objects, endpoints, and parameters

**Create Channel Invite**

Detailed documentation for the create invite endpoint
```
</details>

**5. distance 0.315**: `developers/activities/development-guides.mdx` | User Actions

<details><summary>Chunk text</summary>

```text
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
```
</details>


## [No tool] Hi, what can you help me with?

**1. distance 0.329**: `developers/tutorials/developing-a-user-installable-app.mdx` | Next Steps

<details><summary>Chunk text</summary>

```text
Document: Developing A User-Installable App
Section: Next Steps

## Next Steps

*Yay~!* At this point, you have an app that supports both installation contexts and understand the basics of using metadata to support different contexts. Now you can go explore the documentation for details, or play with the sample app to develop more complex features.

**Interactions documentation**

Explore the Interactions documentation to learn more about receiving and responding to commands and message components

**Github repository**

GitHub repository with sample project
```
</details>

**2. distance 0.341**: `developers/tutorials/configuring-app-metadata-for-linked-roles.mdx` | Tips & Tricks

<details><summary>Chunk text</summary>

```text
Document: Configuring App Metadata for Linked Roles
Section: Tips & Tricks

## Tips & Tricks
```
</details>

**3. distance 0.360**: `developers/tutorials/using-community-invites.mdx` | Resources

<details><summary>Chunk text</summary>

```text
Document: Using Community Invites
Section: Resources

## Resources

For complete API reference details, check out the invite and channel API documentation.

**Invites**

Complete API reference for invite objects, endpoints, and parameters

**Create Channel Invite**

Detailed documentation for the create invite endpoint
```
</details>

**4. distance 0.366**: `developers/activities/development-guides/mobile.mdx` | Supported Platforms: Web, iOS, Android

<details><summary>Chunk text</summary>

```text
Document: Mobile
Section: Supported Platforms: Web, iOS, Android

## Supported Platforms: Web, iOS, Android

By default, your Activity will be launchable on web/desktop. To enable or disable support for Web/iOS/Android, do the following:

- Visit the developer portal
- Select your application
- Select Activities -> Settings in the left-side of the developer portal
- From check the appropriate checkboxes in the developer portal, and save your changes

[Image: supported-platforms]
```
</details>

**5. distance 0.369**: `developers/activities/development-guides.mdx` | Overview

<details><summary>Chunk text</summary>

```text
Document: Activity Development Guides Index
Section: Overview

These guides include suggested development practices, SDK commands, and user flows for you to consider while building your Activity. These will help to provide your users with a consistent and clear experience while interacting with your application.
```
</details>
