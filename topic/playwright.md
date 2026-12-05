# Playwright Tag Taxonomy

Tag taxonomy for Playwright, following the `topic::domain::subdomain`
convention from `ANKI_SYSTEM.md`.

**Root:** `topic::playwright` — all Playwright knowledge lives under this single root.
Search with `tag:topic::playwright*` to find every card.

**Scope:** Covers Playwright for JavaScript/TypeScript — test structure, locators,
actions, assertions, page object model, fixtures, network interception, visual
testing, configuration, CI integration, and debugging. API testing with
Playwright is included. Does not cover Selenium, Cypress, or general testing
theory.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+
cards.

**Related files:**

None.

---

## Table of Contents

- [Mental Model and Architecture](#mental-model-and-architecture)
- [Test Structure](#test-structure)
- [Locators](#locators)
- [Actions](#actions)
- [Assertions — expect](#assertions--expect)
- [Page Object Model](#page-object-model)
- [Fixtures](#fixtures)
- [Network Interception](#network-interception)
- [Dialogs, Frames and Popups](#dialogs-frames-and-popups)
- [Visual Testing](#visual-testing)
- [API Testing](#api-testing)
- [Configuration](#configuration)
- [Debugging and Tracing](#debugging-and-tracing)
- [CI and Reporting](#ci-and-reporting)
- [Bloom's Guidance](#blooms-guidance)

---

## Mental Model and Architecture

```
topic::playwright::model::browser-contexts # BrowserContext: isolated browser session — own cookies, storage, auth state
topic::playwright::model::pages           # Page: single browser tab/window; multiple pages per context
topic::playwright::model::auto-waiting    # auto-waiting: Playwright waits for element to be actionable before acting
topic::playwright::model::actionability   # actionability checks: visible, stable, enabled, not obscured — run before every action
topic::playwright::model::parallelism     # tests run in parallel by default across workers; each worker gets its own context
topic::playwright::model::vs-cypress      # Playwright: multi-browser, no iframe restrictions, true parallel; Cypress: easier DX, Chrome-first
```

---

## Test Structure

```
topic::playwright::structure::test        # test('name', async ({page}) => {...}) — basic test function
topic::playwright::structure::describe    # test.describe('group', () => {...}) — group related tests
topic::playwright::structure::hooks       # beforeAll / afterAll / beforeEach / afterEach — setup and teardown
topic::playwright::structure::skip-only   # test.skip() / test.only() / test.fixme() — run control annotations
topic::playwright::structure::tags        # test.describe/@tag annotation — filter tests by tag in CLI
topic::playwright::structure::parametrize # test.describe with data array or for loop — data-driven tests
topic::playwright::structure::step        # test.step('name', async () => {}) — logical grouping in trace/report
topic::playwright::structure::soft-assert # expect.soft(): continue test on failure; check all failed assertions at end
```

---

## Locators

```
topic::playwright::locator::role          # getByRole('button', {name:'Submit'}) — preferred; uses ARIA roles
topic::playwright::locator::text         # getByText('string') — find by visible text; exact: true for exact match
topic::playwright::locator::label        # getByLabel('Email') — find form control by its label
topic::playwright::locator::placeholder  # getByPlaceholder('Enter email') — find input by placeholder text
topic::playwright::locator::testid       # getByTestId('submit-btn') — find by data-testid attribute
topic::playwright::locator::title        # getByTitle('Close dialog') — find by title attribute
topic::playwright::locator::css-xpath    # locator('css') / locator('xpath=//...') — fallback; prefer semantic locators
topic::playwright::locator::filter       # locator.filter({hasText:'...'}) — narrow down matching locators
topic::playwright::locator::nth          # locator.nth(0) — pick specific item from list; first() / last()
topic::playwright::locator::chaining     # locator chaining: page.getByRole('list').getByRole('listitem') — scope to parent
topic::playwright::locator::stable       # stable locators: prefer role/label/testid over CSS classes that change with builds
```

---

## Actions

```
topic::playwright::action::click         # locator.click() — auto-waits for actionability; options: button, modifiers, position
topic::playwright::action::fill          # locator.fill('value') — clear and type; triggers input events
topic::playwright::action::type          # locator.pressSequentially('text') — types char by char; use for key-by-key behavior
topic::playwright::action::press         # locator.press('Enter') / keyboard shortcuts: 'Control+A'
topic::playwright::action::select        # locator.selectOption('value') — select by value, label, or index
topic::playwright::action::check         # locator.check() / uncheck() — checkbox and radio operations
topic::playwright::action::hover         # locator.hover() — trigger CSS :hover; use for tooltips and menus
topic::playwright::action::focus         # locator.focus() / blur() — explicit focus management
topic::playwright::action::drag          # locator.dragTo(target) — drag and drop; dragAndDrop on page
topic::playwright::action::upload        # locator.setInputFiles('path') — file upload on <input type="file">
topic::playwright::action::scroll        # locator.scrollIntoViewIfNeeded() / page.mouse.wheel()
topic::playwright::action::navigate      # page.goto('url') / page.goBack() / page.goForward() / page.reload()
```

---

## Assertions — expect

```
topic::playwright::assert::to-be-visible  # expect(locator).toBeVisible() — element is in DOM and visible
topic::playwright::assert::to-have-text   # expect(locator).toHaveText('string') — full or partial text match
topic::playwright::assert::to-have-value  # expect(locator).toHaveValue('val') — form input current value
topic::playwright::assert::to-be-checked  # expect(locator).toBeChecked() — checkbox/radio is checked
topic::playwright::assert::to-be-enabled  # expect(locator).toBeEnabled() / toBeDisabled()
topic::playwright::assert::to-have-url    # expect(page).toHaveURL(/regex/) — current page URL match
topic::playwright::assert::to-have-title  # expect(page).toHaveTitle('str') — page <title>
topic::playwright::assert::to-have-count  # expect(locator).toHaveCount(n) — number of matching elements
topic::playwright::assert::to-have-attr   # expect(locator).toHaveAttribute('attr', 'value')
topic::playwright::assert::to-have-class  # expect(locator).toHaveClass(/className/)
topic::playwright::assert::not            # expect(locator).not.toBeVisible() — negate any assertion
topic::playwright::assert::polling        # all web-first assertions auto-retry until timeout — no manual waits needed
topic::playwright::assert::timeout        # default assertion timeout 5s (configurable); separate from action timeout
```

---

## Page Object Model

```
topic::playwright::pom::concept           # POM: encapsulate page interactions in a class — separates test logic from selectors
topic::playwright::pom::class-structure   # class has constructor({page}), locators as getters, action methods, assertion methods
topic::playwright::pom::fixture-integration # expose POM via Playwright fixture — inject as test parameter
topic::playwright::pom::component-objects # component objects for repeated UI (header, nav, modal) — compose into page objects
topic::playwright::pom::avoid-assertions  # POM best practice: keep assertions in tests, not in POM — separation of concerns
```

---

## Fixtures

```
topic::playwright::fixture::builtin       # built-in fixtures: page, context, browser, browserName, request
topic::playwright::fixture::custom        # test.extend({myFixture: async ({page}, use) => { ... await use(value) ... }})
topic::playwright::fixture::scope         # fixture scope: test (default) or worker — worker fixtures shared across tests in worker
topic::playwright::fixture::auth          # storageState fixture: save auth state once, reuse across tests — fast auth
topic::playwright::fixture::override      # override built-in fixtures: extend test to modify default page/context options
topic::playwright::fixture::auto          # auto: true — fixture runs for every test without being listed as parameter
```

---

## Network Interception

```
topic::playwright::network::route         # page.route('**/api/**', handler) — intercept requests matching pattern
topic::playwright::network::mock          # route.fulfill({status, body, json}) — mock response without hitting server
topic::playwright::network::modify        # route.continue({headers, postData}) — modify request and forward
topic::playwright::network::abort         # route.abort() — simulate network failure
topic::playwright::network::wait-for      # page.waitForResponse('**/api/users') — wait for specific network call
topic::playwright::network::har           # page.routeFromHAR('file.har') — replay recorded network from HAR file
topic::playwright::network::request-obj   # request object: url(), method(), headers(), postData(); response: status(), json()
```

---

## Dialogs, Frames and Popups

```
topic::playwright::dialog::handle         # page.on('dialog', d => d.accept()|dismiss()) — handle alert/confirm/prompt
topic::playwright::frame::locator         # page.frameLocator('iframe[name=...]') — scope locators inside iframe
topic::playwright::popup::wait            # const popup = await page.waitForEvent('popup') — capture new tab on click
topic::playwright::popup::context         # popup is a Page in the same BrowserContext — shares cookies/auth
```

---

## Visual Testing

```
topic::playwright::visual::screenshot     # expect(page).toHaveScreenshot('name.png') — pixel comparison with baseline
topic::playwright::visual::element-shot   # expect(locator).toHaveScreenshot() — screenshot of specific element
topic::playwright::visual::update         # npx playwright test --update-snapshots — regenerate baselines
topic::playwright::visual::threshold      # maxDiffPixels / maxDiffPixelRatio options — tolerate minor rendering diffs
topic::playwright::visual::mask           # mask: [locator] option — exclude dynamic regions (dates, avatars) from diff
```

---

## API Testing

```
topic::playwright::api::request-context   # APIRequestContext: request fixture or playwright.request — for HTTP API tests
topic::playwright::api::get-post          # request.get(url) / post(url, {data}) / put / patch / delete
topic::playwright::api::expect-response   # expect(response).toBeOK() — status 200-299; response.json() for body
topic::playwright::api::shared-auth       # share auth state between UI and API tests via storageState
topic::playwright::api::setup-teardown    # use API calls in beforeAll/afterEach for test data setup — faster than UI
```

---

## Configuration

```
topic::playwright::config::playwright-config # playwright.config.ts: projects, baseURL, timeout, retries, reporter
topic::playwright::config::projects       # projects: run same tests on multiple browsers/devices; each project is a config slice
topic::playwright::config::base-url       # baseURL: page.goto('/path') resolves against baseURL — keep tests environment-agnostic
topic::playwright::config::timeouts       # actionTimeout, navigationTimeout, testTimeout — three separate timeout levels
topic::playwright::config::retries        # retries: N — retry failed tests N times; retries:2 is common in CI
topic::playwright::config::workers        # workers: number of parallel workers; workers:1 for serial execution
topic::playwright::config::storage-state  # storageState: path to saved auth state JSON — inject into project/test context
topic::playwright::config::use            # use: {} — default options for all tests: viewport, locale, permissions, extraHTTPHeaders
```

---

## Debugging and Tracing

```
topic::playwright::debug::ui-mode         # npx playwright test --ui — interactive test runner with time-travel
topic::playwright::debug::headed          # --headed flag — run tests in visible browser
topic::playwright::debug::debug-flag      # PWDEBUG=1 — opens Playwright Inspector; pauses at each action
topic::playwright::debug::pause           # await page.pause() — pause test at that point; open Inspector
topic::playwright::debug::trace          # trace: 'on'|'retain-on-failure' — records screenshots, actions, network, console
topic::playwright::debug::trace-viewer    # npx playwright show-trace trace.zip — view recorded trace in browser
topic::playwright::debug::codegen        # npx playwright codegen url — record interactions and generate test code
topic::playwright::debug::console        # page.on('console', msg => ...) — capture browser console in Node
```

---

## CI and Reporting

```
topic::playwright::ci::github-actions     # uses: microsoft/playwright-github-action or npx playwright install --with-deps
topic::playwright::ci::sharding           # --shard=1/4 -- split test suite across CI jobs; merge reports with merge-reports
topic::playwright::ci::html-report        # npx playwright show-report — HTML report with screenshots, traces, video
topic::playwright::ci::blob-reporter      # blob reporter: intermediate format for merging sharded runs
topic::playwright::ci::video             # video: 'retain-on-failure' — attach video to failed tests only
```

---

## Bloom's Guidance

### Bloom's — the most common gap for Playwright

| Area       | Most common gap                                                        | Hardest level to reach                                                    |
|------------|------------------------------------------------------------------------|---------------------------------------------------------------------------|
| Locators   | `bloom::apply` — choosing the most stable locator for an element       | `bloom::evaluate` — refactoring brittle CSS selectors across a test suite |
| Assertions | `bloom::understand` — why web-first assertions don't need manual waits | `bloom::analyze` — diagnosing flaky tests caused by race conditions       |
| Fixtures   | `bloom::apply` — writing a custom fixture and sharing auth state       | `bloom::evaluate` — worker vs test scope for a given fixture              |
| POM        | `bloom::apply` — building a clean POM for a multi-page flow            | `bloom::evaluate` — when POM adds complexity vs when it pays off          |
