# FitVibe: every project file and where the code lives

Reviewed 29 October 2026. This map describes the current local files, not hypothetical features.

## Read this first

- `app/` decides which page or backend endpoint a URL opens.
- `components/` contains the interface displayed on those pages.
- `hooks/` coordinates React state and browser actions.
- `lib/` contains reusable calculations, business rules and service helpers.
- `models/` defines the MongoDB document structure.
- `utils/` contains the database connector and browser registration validation.
- `types/` describes TypeScript data shapes; it does not run business logic.
- `tests/` verifies selected pure logic.

`page.tsx` is a screen, `layout.tsx` is a shared wrapper, `loading.tsx` is a loading view, and `route.ts` is an HTTP handler. The `(auth)` folder groups files without adding `/auth` to their page URLs. `.tsx` supports JSX; `.ts` normally holds TypeScript logic; `.d.ts` declares types.

The inventory covers application files, configuration, static assets and study artifacts. Dependency internals in `node_modules/`, generated build internals in `.next/`, and Git internals in `.git/` are grouped at the end instead of listing thousands of generated files. Secret environment contents are not reproduced.

## The five main code paths

### A. Exercise tracking

`app/dashboard/page.tsx` → `components/dashboard/dashboard.tsx` → `components/dashboard/live-tracking.tsx` → `hooks/useExerciseCounter.ts`.

The hook uses `lib/pose-engine.ts` to load the model, `lib/pose.ts` for geometry, and `lib/exercise-counter.ts` to decide whether a repetition counts. Completed count batches go to `app/api/user/update/route.ts`.

### B. Rewards and challenges

Workout route → `lib/rewards.ts` → `models/workout.ts` and `models/user.ts` → `lib/challenge-progress.ts` → `lib/challenges.ts`. Leaderboard cache invalidation uses `lib/redis.ts`.

### C. Login and cookies

Login page → `components/auth/login/login-form.tsx` → NextAuth handler → `lib/auth.ts` → `utils/db.ts` and `models/user.ts`. `middleware.ts` protects navigation; `getSessionUser()` protects backend operations. Cookie behavior comes from NextAuth and its configuration, not a separate custom cookie component.

### D. Registration

Register page → `components/auth/register/register-form.tsx` → `app/api/auth/send-otp/route.ts` → `lib/otp.ts` and `models/otpModel.ts` → `app/api/auth/register/route.ts` → `models/user.ts`.

### E. Redemption

Rewards page → `components/dashboard/rewards-store.tsx` → product/current-user APIs → `app/api/user/purchase/route.ts` → `models/product.ts`, `models/user.ts`, `models/purchase.ts` → optional `app/api/user/sendEmail/route.ts`.

## File-by-file inventory

Each entry says what is implemented there. Main declarations and their current line numbers are included where useful; line numbers can change after edits.

## 1. Pages and shared layouts

### [app/layout.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/layout.tsx>)

Root HTML layout: metadata, Outfit font, global CSS, session provider and toast notifications. Wraps every page.

Main declarations: [metadata](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/layout.tsx:15>), [viewport](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/layout.tsx:23>), [RootLayout](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/layout.tsx:29>).

### [app/page.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/page.tsx>)

Public home route (/): assembles the landing Navbar, Hero and Footer.

Main declarations: [Home](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/page.tsx:5>).

### [app/globals.css](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/globals.css>)

Global Tailwind layers, theme variables and base CSS shared across pages.

### [app/favicon.ico](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/favicon.ico>)

Browser-tab icon; an image asset rather than application logic.

### [app/(auth)/login/page.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/(auth)/login/page.tsx>)

Route /login: supplies page metadata and renders LoginForm inside AuthShell.

Main declarations: [metadata](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/(auth)/login/page.tsx:5>), [LoginPage](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/(auth)/login/page.tsx:10>).

### [app/(auth)/register/page.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/(auth)/register/page.tsx>)

Route /register: renders RegisterForm inside the same AuthShell, with registration copy.

Main declarations: [metadata](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/(auth)/register/page.tsx:5>), [RegisterPage](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/(auth)/register/page.tsx:10>).

### [app/(auth)/otp/page.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/(auth)/otp/page.tsx>)

Route /otp: currently a placeholder displaying “page”; the actual OTP controls are inside RegisterForm.

### [app/dashboard/layout.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/dashboard/layout.tsx>)

Shared dashboard wrapper: dark ThemeProvider, common top navbar and page content. This is why dashboard routes retain the same navigation.

Main declarations: [metadata](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/dashboard/layout.tsx:5>), [DashboardLayout](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/dashboard/layout.tsx:10>).

### [app/dashboard/loading.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/dashboard/loading.tsx>)

Dashboard route loading UI: skeleton blocks and loading status while navigation resolves.

Main declarations: [DashboardLoading](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/dashboard/loading.tsx:1>).

### [app/dashboard/page.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/dashboard/page.tsx>)

Route /dashboard: renders the main dashboard component.

### [app/dashboard/challenges/page.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/dashboard/challenges/page.tsx>)

Route /dashboard/challenges: renders the challenges screen.

### [app/dashboard/rewards/page.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/dashboard/rewards/page.tsx>)

Route /dashboard/rewards: renders the rewards store.

### [app/dashboard/leaderboard/page.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/dashboard/leaderboard/page.tsx>)

Route /dashboard/leaderboard: wraps the leaderboard component in a full-page layout and hides its full-page link. The underlying API still returns five users.

Main declarations: [LeaderboardPage](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/dashboard/leaderboard/page.tsx:3>).

### [app/dashboard/addpose/page.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/dashboard/addpose/page.tsx>)

Route /dashboard/addpose: page wrapper and title for creating a saved custom pose.

Main declarations: [AddPosePage](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/dashboard/addpose/page.tsx:3>).

### [app/dashboard/profile/page.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/dashboard/profile/page.tsx>)

Route /dashboard/profile: page wrapper and title for the profile update form.

Main declarations: [ProfilePage](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/dashboard/profile/page.tsx:3>).

## 2. Landing-page components

### [components/Landing/Navbar.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/Landing/Navbar.tsx>)

Public top navigation, desktop section links, login/get-started links and an accessible mobile toggle. Escape and link selection close the mobile menu.

Main declarations: [Navbar](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/Landing/Navbar.tsx:15>).

### [components/Landing/Hero.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/Landing/Hero.tsx>)

Server-rendered homepage content: main heading, illustrative tracker preview, feature cards, supported movements, how-it-works steps, FAQ disclosures and signup CTA. The preview is an example, not live inference.

Main declarations: [TrackerPreview](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/Landing/Hero.tsx:17>), [Hero](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/Landing/Hero.tsx:54>).

### [components/Landing/Footer.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/Landing/Footer.tsx>)

Homepage footer, attribution and navigation links.

Main declarations: [Footer](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/Landing/Footer.tsx:3>).

### [components/Landing/Hero3DBackground.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/Landing/Hero3DBackground.tsx>)

Older Three.js/React Three Fiber visual background with animated 3D content. It is not imported by the current Hero; only the unused dynamic-import wrapper references it.

Main declarations: [Dumbbell](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/Landing/Hero3DBackground.tsx:11>), [Kettlebell](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/Landing/Hero3DBackground.tsx:34>), [Hero3DBackground](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/Landing/Hero3DBackground.tsx:52>).

## 3. Authentication interface

### [components/auth/auth-shell.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/auth/auth-shell.tsx>)

Shared black/yellow login and registration layout: branding, back-to-home link, feature explanation and form card.

Main declarations: [AuthShell](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/auth/auth-shell.tsx:6>).

### [components/auth/login/login-form.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/auth/login/login-form.tsx>)

Email/password state, credentials signIn call, Google sign-in, loading/errors and link to registration. Redirects to dashboard after successful login.

Main declarations: [LoginForm](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/auth/login/login-form.tsx:12>).

### [components/auth/register/register-form.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/auth/register/register-form.tsx>)

Name/email/password/confirmation/OTP form, client validation, request-code action, registration request and login after successful registration. Supports the development OTP response.

Main declarations: [RegisterForm](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/auth/register/register-form.tsx:17>).

### [components/providers/page.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/providers/page.tsx>)

Client wrapper around NextAuth SessionProvider. Makes session information available to client components without hiding server-rendered content until mount.

Main declarations: [Providers](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/providers/page.tsx:4>).

## 4. Dashboard interface

### [components/dashboard/dashboard.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/dashboard/dashboard.tsx>)

Composes UserOverview, DailyProgressChart, LiveTracking and Leaderboard into the main dashboard layout.

### [components/dashboard/dashboard-navbar.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/dashboard/dashboard-navbar.tsx>)

Shared top navigation, active route styling, profile menu, sign-out, mobile navigation and route-prefetch handlers.

Main declarations: [DashboardNavbar](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/dashboard/dashboard-navbar.tsx:41>).

### [components/dashboard/live-tracking.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/dashboard/live-tracking.tsx>)

Exercise selection, start/stop controls, camera video and canvas, rep counts, exercise instructions and feedback. Uses useExerciseCounter; reads EXERCISE_GUIDES for setup information.

Main declarations: [LiveTracking](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/dashboard/live-tracking.tsx:10>).

### [components/dashboard/user-overview.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/dashboard/user-overview.tsx>)

Fetches /api/getCurrUser and displays account-level calorie, token and ranking information, including loading/error handling.

Main declarations: [UserOverview](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/dashboard/user-overview.tsx:13>).

### [components/dashboard/daily-progress-chart.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/dashboard/daily-progress-chart.tsx>)

Recharts seven-day bar chart. IMPORTANT: the displayed Monday-Sunday values come from a hard-coded chartData array, not saved workout history.

Main declarations: [description](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/dashboard/daily-progress-chart.tsx:9>), [DailyProgressChart](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/dashboard/daily-progress-chart.tsx:32>).

### [components/dashboard/leaderboard.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/dashboard/leaderboard.tsx>)

Fetches /api/getTopUsers, displays top-five users with rank icons and refresh, and optionally links to the full-page route. React rows use user.id, not a potentially duplicated name.

Main declarations: [Leaderboard](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/dashboard/leaderboard.tsx:22>).

### [components/dashboard/challenges.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/dashboard/challenges.tsx>)

Fetches challenge definitions/progress, renders challenge cards and handles starting challenges through the API.

Main declarations: [ChallengesDashboard](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/dashboard/challenges.tsx:37>).

### [components/dashboard/rewards-store.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/dashboard/rewards-store.tsx>)

Fetches products and current token balance; submits redemption requests, requests confirmation email and refreshes user data afterward.

Main declarations: [RewardsDashboard](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/dashboard/rewards-store.tsx:27>).

### [components/dashboard/profile-management.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/dashboard/profile-management.tsx>)

Profile form using React Hook Form; edits name and password fields and calls /api/user/updateUserProfile with feedback through toasts.

Main declarations: [UpdateProfileForm](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/dashboard/profile-management.tsx:19>), [onSubmit](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/dashboard/profile-management.tsx:39>).

### [components/dashboard/pose-creation.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/dashboard/pose-creation.tsx>)

Active Add Pose UI: upload an image, lazily initialize MoveNet, detect/draw landmarks and submit the detected keypoints to /api/user/addPose.

Main declarations: [PoseCreation](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/dashboard/pose-creation.tsx:10>), [initDetector](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/dashboard/pose-creation.tsx:26>).

### [components/dashboard/ExerciseCreator.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/dashboard/ExerciseCreator.tsx>)

Alternative image-based exercise configuration component: accepts a detector prop, computes joint angles and sends a named configuration to an onExerciseCreated callback. Not the component used by the current Add Pose route.

Main declarations: [ExerciseCreator](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/dashboard/ExerciseCreator.tsx:18>).

### [components/dashboard/rewards-section.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/dashboard/rewards-section.tsx>)

Older/static rewards-card component with two hard-coded rewards and a Redeem button without the active store's purchase flow. No importer was found in the current source.

Main declarations: [RewardsSection](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/dashboard/rewards-section.tsx:21>).

### [components/dashboard/params.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/dashboard/params.ts>)

Drawing defaults: line width, point radius, colors, video size and confidence threshold. No current source importer was found; active tracker uses its own values.

Main declarations: [DEFAULT_LINE_WIDTH](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/dashboard/params.ts:1>), [DEFAULT_RADIUS](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/dashboard/params.ts:2>), [KEYPOINT_COLOR](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/dashboard/params.ts:3>), [SELECTED_KEYPOINT_COLOR](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/dashboard/params.ts:4>), [DEFAULT_TRACE_COLOR](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/dashboard/params.ts:5>), [DEFAULT_SKELETON_COLOR](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/dashboard/params.ts:6>), [DEFAULT_VIDEO_SIZE](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/dashboard/params.ts:7>), [SKELETON_CONFIDENCE](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/dashboard/params.ts:8>).

### [components/dashboard/theme-provider.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/dashboard/theme-provider.tsx>)

Wrapper around next-themes ThemeProvider, used by the shared dashboard layout.

Main declarations: [ThemeProvider](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/dashboard/theme-provider.tsx:5>).

### [components/dashboard/theme-toggle.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/dashboard/theme-toggle.tsx>)

Light/dark theme toggle component. No current source importer was found.

Main declarations: [ThemeToggle](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/dashboard/theme-toggle.tsx:7>).

## 5. Hooks: browser state and lifecycle

### [hooks/useExerciseCounter.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/hooks/useExerciseCounter.ts>)

Main tracking coordinator: camera acquisition/cleanup, detector lifecycle, inference loop, pose drawing, exercise state, rep counting, feedback timers, saved poses and debounced workout submission. This is the central file to read after the tracker UI.

Main declarations: [useExerciseCounter](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/hooks/useExerciseCounter.ts:41>), [initDetector](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/hooks/useExerciseCounter.ts:113>), [startCamera](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/hooks/useExerciseCounter.ts:145>).

### [hooks/use-toast.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/hooks/use-toast.ts>)

Shared toast state/reducer and helper functions to add, update, dismiss and remove transient notifications. Exposes toast and useToast.

Main declarations: [genId](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/hooks/use-toast.ts:26>), [reducer](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/hooks/use-toast.ts:73>), [dispatch](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/hooks/use-toast.ts:130>), [toast](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/hooks/use-toast.ts:139>), [useToast](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/hooks/use-toast.ts:169>).

## 6. Exercise, reward and shared business logic

### [lib/pose-engine.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/pose-engine.ts>)

Lazy-imports TensorFlow.js, pose-detection and the WebGL backend. Shares the library-loading promise, waits for runtime readiness and permits retry after a loading failure.

Main declarations: [loadPoseEngine](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/pose-engine.ts:5>).

### [lib/pose.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/pose.ts>)

Geometry helpers: calculateAngle, confidence-gated getAngle, bounding-box normalizePose and heuristic poseSimilarity. Defines 17 keypoints and a 0.4 confidence threshold for angle/similarity use.

Main declarations: [MIN_KEYPOINT_SCORE](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/pose.ts:8>), [MOVENET_KEYPOINT_COUNT](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/pose.ts:9>), [calculateAngle](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/pose.ts:11>), [getAngle](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/pose.ts:18>), [normalizePose](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/pose.ts:34>), [poseSimilarity](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/pose.ts:62>).

### [lib/exercise-counter.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/exercise-counter.ts>)

EXERCISE_GUIDES for five exercises; start/middle/end thresholds, range and duration; CounterState and evaluateExercise state machine; live feedback and missed-rep explanations. This is where “does this movement count?” is decided.

Main declarations: [EXERCISE_GUIDES](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/exercise-counter.ts:27>), [createCounterState](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/exercise-counter.ts:101>), [reached](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/exercise-counter.ts:105>), [instruction](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/exercise-counter.ts:109>), [reset](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/exercise-counter.ts:113>), [evaluateExercise](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/exercise-counter.ts:117>).

### [lib/rewards.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/rewards.ts>)

Reward formula and limits: max 1000 reps per request, 2000 daily; currently calories = reps * 5, points = reps and tokens = reps * 10. Also calculates percentile. The MET formula is proposed in the guide, not implemented here.

Main declarations: [MAX_REPS_PER_SUBMISSION](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/rewards.ts:1>), [MAX_DAILY_REPS](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/rewards.ts:2>), [calculateWorkoutReward](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/rewards.ts:10>), [calculatePercentile](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/rewards.ts:27>).

### [lib/challenges.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/challenges.ts>)

Supported exercise names, four challenge definitions, reward amounts and requirements; getChallengeById and isChallengeComplete. Displayed time-limit strings live here.

Main declarations: [SUPPORTED_EXERCISES](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/challenges.ts:8>), [CHALLENGES](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/challenges.ts:34>), [getChallengeById](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/challenges.ts:73>), [isChallengeComplete](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/challenges.ts:77>).

### [lib/challenge-progress.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/challenge-progress.ts>)

Loads active user challenges, aggregates workout reps since each start and conditionally marks completion plus awards tokens in one user-document update.

Main declarations: [evaluateChallenges](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/challenge-progress.ts:8>).

### [lib/catalog.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/catalog.ts>)

Default reward product catalog and ensureProductsSeeded logic used before product reads/redemption. Product prices originate on the server.

Main declarations: [CATALOG](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/catalog.ts:12>), [ensureProductsSeeded](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/catalog.ts:51>).

### [lib/auth.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/auth.ts>)

NextAuth providers, credentials password comparison, Google user upsert, JWT/session callbacks and 30-day session configuration. getSessionUser resolves the authenticated account from MongoDB.

Main declarations: [authOptions](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/auth.ts:61>), [getSessionUser](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/auth.ts:133>).

### [lib/otp.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/otp.ts>)

Cryptographic six-digit OTP generation, bcrypt hashing, database record creation, expiry/attempt validation and successful one-time consumption.

Main declarations: [issueOtp](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/otp.ts:12>), [verifyAndConsumeOtp](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/otp.ts:27>).

### [lib/validation.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/validation.ts>)

Server-side runtime validation for objects, normalized email, names, passwords, positive integers, OTP format and 17-point pose payloads. TypeScript types alone do not replace these checks.

Main declarations: [EMAIL_PATTERN](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/validation.ts:1>), [isRecord](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/validation.ts:3>), [normalizeEmail](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/validation.ts:7>), [validateName](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/validation.ts:13>), [validatePassword](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/validation.ts:19>), [parsePositiveInteger](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/validation.ts:32>), [validatePoseKeypoints](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/validation.ts:50>), [validateOtp](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/validation.ts:83>).

### [lib/redis.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/redis.ts>)

Redis client connection, getCached cache-aside wrapper, wildcard cache invalidation through SCAN, and shutdown cleanup. Cache failure falls back to the database fetch.

Main declarations: [getRedisClient](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/redis.ts:5>), [getCached](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/redis.ts:32>), [invalidateCache](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/redis.ts:53>), [closeRedis](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/redis.ts:75>).

### [lib/rate-limit.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/rate-limit.ts>)

Redis fixed-window request counters and local-memory fallback. With failClosed false, Redis failure allows the request; with true, it uses a process-local limiter rather than blocking all traffic.

Main declarations: [checkMemoryLimit](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/rate-limit.ts:12>), [pruneMemoryLimits](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/rate-limit.ts:25>), [isRateLimited](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/rate-limit.ts:32>).

### [lib/api.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/api.ts>)

Shared JSON success/error responses, safe JSON parsing and client-IP extraction from request headers.

Main declarations: [apiError](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/api.ts:4>), [apiSuccess](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/api.ts:8>), [readJson](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/api.ts:12>), [getClientIp](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/api.ts:21>).

### [lib/config.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/config.ts>)

Environment-backed application URL, database URI/name, production detection and SMTP configuration. Does not itself contain the secret values.

Main declarations: [DB_NAME](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/config.ts:1>), [getAppUrl](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/config.ts:3>), [isProduction](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/config.ts:7>), [getEmailConfig](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/config.ts:20>), [getMongoUri](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/config.ts:40>).

### [lib/logger.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/logger.ts>)

Structured JSON logging functions with level, timestamp, message and optional metadata/error.

Main declarations: [write](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/logger.ts:3>), [logInfo](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/logger.ts:21>), [logWarn](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/logger.ts:25>), [logError](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/logger.ts:29>).

### [lib/utils.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/utils.ts>)

cn helper combining clsx and tailwind-merge to construct CSS class strings and resolve conflicting Tailwind utilities.

Main declarations: [cn](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/utils.ts:4>).

### [lib/dynamic-imports.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/dynamic-imports.tsx>)

Optional dynamic wrappers for the old 3D hero, LiveTracking and ExerciseCreator, with loading placeholders. No active source import of this module was found; the current ML lazy-loading path is lib/pose-engine.ts.

Main declarations: [Hero3DBackground](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/dynamic-imports.tsx:5>), [LiveTracking](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/dynamic-imports.tsx:16>), [ExerciseCreator](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/lib/dynamic-imports.tsx:32>).

## 7. API routes: backend request entry points

### [app/api/auth/[...nextauth]/route.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/api/auth/[...nextauth]/route.ts>)

GET/POST NextAuth catch-all handler wired to authOptions. Handles the library's sign-in, callbacks, session and sign-out endpoints.

### [app/api/auth/send-otp/route.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/api/auth/send-otp/route.ts>)

POST: validate email, apply IP/email rate limits, issue OTP and send through Nodemailer. Non-production fallback may return a development code; production does not use that fallback.

Main declarations: [POST](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/api/auth/send-otp/route.ts:11>).

### [app/api/auth/verify-otp/route.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/api/auth/verify-otp/route.ts>)

POST: validate email/code, rate limit, verify and consume the OTP. A successful call uses up the code; registration separately consumes a code too.

Main declarations: [POST](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/api/auth/verify-otp/route.ts:9>).

### [app/api/auth/register/route.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/api/auth/register/route.ts>)

POST: validate signup details, limit attempts, check existing account, consume OTP, hash password and create User; handles duplicate email errors.

Main declarations: [POST](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/api/auth/register/route.ts:18>).

### [app/api/getCurrUser/route.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/api/getCurrUser/route.ts>)

GET: authenticate, count higher/lower-scoring users, calculate rank and percentile, and return current points/calories/tokens.

Main declarations: [dynamic](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/api/getCurrUser/route.ts:8>), [GET](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/api/getCurrUser/route.ts:10>).

### [app/api/getTopUsers/route.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/api/getTopUsers/route.ts>)

GET: authenticate, query users ordered by points and creation time, map public leaderboard fields including stable id, and cache the top five for 60 seconds.

Main declarations: [dynamic](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/api/getTopUsers/route.ts:8>), [fetchTopUsers](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/api/getTopUsers/route.ts:12>), [GET](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/api/getTopUsers/route.ts:29>).

### [app/api/products/route.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/api/products/route.ts>)

GET: authenticate, ensure catalog seed data exists, then return active products sorted by price.

Main declarations: [GET](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/api/products/route.ts:8>).

### [app/api/user/update/route.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/api/user/update/route.ts>)

PUT: validate submitted workout identity/exercise/reps, enforce limits, calculate rewards, insert Workout, update User totals, evaluate challenges and invalidate leaderboard cache. IMPORTANT: currently increments tokens while User's field is token.

Main declarations: [PUT](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/api/user/update/route.ts:15>).

### [app/api/user/challenges/route.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/api/user/challenges/route.ts>)

GET: build progress from workout history and challenge membership. POST: start a known challenge with a conditional update that avoids adding the same membership again.

Main declarations: [GET](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/api/user/challenges/route.ts:11>), [POST](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/api/user/challenges/route.ts:79>).

### [app/api/user/purchase/route.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/api/user/purchase/route.ts>)

POST: authenticate and rate limit, resolve an active product, atomically debit token when balance is sufficient, then create Purchase. Debit and receipt creation are currently separate writes.

Main declarations: [POST](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/api/user/purchase/route.ts:14>).

### [app/api/user/sendEmail/route.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/api/user/sendEmail/route.ts>)

POST: authenticate, look up the user's completed purchase, check emailSentAt, send SMTP confirmation and save the timestamp. This sends confirmation; it is not a shipping integration.

Main declarations: [POST](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/api/user/sendEmail/route.ts:13>).

### [app/api/user/updateUserProfile/route.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/api/user/updateUserProfile/route.ts>)

PUT: validate profile updates; verify current password when changing an existing password; hash replacement and save the user.

Main declarations: [PUT](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/api/user/updateUserProfile/route.ts:11>).

### [app/api/user/addPose/route.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/api/user/addPose/route.ts>)

POST: validate saved-pose keypoints/name, check the 50-pose limit and append the pose to the authenticated user's customPoses.

Main declarations: [POST](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/api/user/addPose/route.ts:11>).

### [app/api/user/getPoses/route.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/api/user/getPoses/route.ts>)

GET: return only the authenticated user's customPoses array.

Main declarations: [GET](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/api/user/getPoses/route.ts:6>).

### [app/api/health/route.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/api/health/route.ts>)

GET: return status ok. Liveness response only; does not test MongoDB, Redis or SMTP.

Main declarations: [GET](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/app/api/health/route.ts:3>).

## 8. Database models

### [models/user.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/models/user.ts>)

User Mongoose schema/interfaces: unique email, hidden password hash, provider, image, points, singular token balance, calories, embedded challenge entries and custom poses. Uses fitvibe_users.

Main declarations: [userChallengeSchema](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/models/user.ts:39>), [poseSchema](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/models/user.ts:46>), [userSchema](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/models/user.ts:58>), [User](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/models/user.ts:103>).

### [models/workout.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/models/workout.ts>)

Workout event schema: user, clientWorkoutId, exercise, reps, reward snapshot and createdAt. Declares unique user/clientWorkoutId and query indexes. Uses fitvibe_workouts.

Main declarations: [workoutSchema](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/models/workout.ts:15>), [Workout](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/models/workout.ts:31>).

### [models/product.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/models/product.ts>)

Product schema: unique slug, name, description, image, price, features and active flag. Uses fitvibe_products.

Main declarations: [productSchema](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/models/product.ts:13>), [Product](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/models/product.ts:26>).

### [models/purchase.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/models/purchase.ts>)

Purchase schema: user/product references, slug and token-price snapshot, completed/refunded status, emailSentAt and creation timestamp. Uses fitvibe_purchases.

Main declarations: [purchaseSchema](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/models/purchase.ts:13>), [Purchase](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/models/purchase.ts:27>).

### [models/otpModel.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/models/otpModel.ts>)

OTP schema: email, hash, expiresAt, failed attempts and createdAt. Defines a five-minute lifetime, five-attempt maximum and TTL expiry index.

Main declarations: [OTP_TTL_SECONDS](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/models/otpModel.ts:3>), [OTP_MAX_ATTEMPTS](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/models/otpModel.ts:4>), [OtpSchema](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/models/otpModel.ts:14>).

## 9. Utilities and TypeScript contracts

### [utils/db.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/utils/db.ts>)

Mongoose connection helper: checks MONGO_URI, chooses the database, caches the connection and in-flight promise, and resets the promise after connection failure.

Main declarations: [DB_NAME](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/utils/db.ts:3>), [connectDB](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/utils/db.ts:14>).

### [utils/validation-utils.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/utils/validation-utils.ts>)

Registration-form validation used by the browser: name, email, password requirements, matching confirmation and OTP format. Separate from authoritative server validators.

Main declarations: [validateRegistrationForm](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/utils/validation-utils.ts:1>).

### [types/user.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/types/user.ts>)

Interfaces for lean user/challenge/pose data and the current-user API response. Explains the DB token versus response tokens naming.

### [types/next-auth.d.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/types/next-auth.d.ts>)

Type augmentation adding user.id and points to NextAuth session/user/JWT shapes. Declares types; does not implement authentication.

### [types/assets.d.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/types/assets.d.ts>)

TypeScript module declarations allowing image/audio asset imports.

## 10. Reusable UI building blocks

### [components/ui/avatar.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/ui/avatar.tsx>)

Avatar root, image and fallback wrappers based on Radix.

### [components/ui/button.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/ui/button.tsx>)

Shared Button component, variants and sizes; supports rendering another element through asChild.

### [components/ui/card.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/ui/card.tsx>)

Card container plus header, title, description, content and footer.

### [components/ui/chart.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/ui/chart.tsx>)

Recharts styling/context helpers, tooltip and legend components.

Main declarations: [useChart](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/ui/chart.tsx:27>), [getPayloadConfigFromPayload](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/ui/chart.tsx:324>).

### [components/ui/context-menu.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/ui/context-menu.tsx>)

Right-click/context-menu primitives, items, submenus and selection controls.

### [components/ui/dropdown-menu.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/ui/dropdown-menu.tsx>)

Dropdown primitives used by menus such as the dashboard account menu.

### [components/ui/form.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/ui/form.tsx>)

React Hook Form integration: field context, labels, controls, descriptions and validation messages.

### [components/ui/hover-card.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/ui/hover-card.tsx>)

Hover-triggered information card primitives.

### [components/ui/input.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/ui/input.tsx>)

Styled reusable single-line input with focus and disabled states.

### [components/ui/input-otp.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/ui/input-otp.tsx>)

Segmented OTP-input UI primitives. Having this file does not mean every OTP form uses it; registration currently uses an ordinary Input.

### [components/ui/label.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/ui/label.tsx>)

Reusable accessible label component built on Radix Label.

### [components/ui/pagination.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/ui/pagination.tsx>)

Pagination navigation, numbered links, previous/next and ellipsis UI. Does not implement backend pagination.

### [components/ui/skeleton.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/ui/skeleton.tsx>)

Placeholder block for loading layouts.

Main declarations: [Skeleton](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/ui/skeleton.tsx:3>).

### [components/ui/table.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/ui/table.tsx>)

Styled table, header/body/footer, rows, cells and caption.

### [components/ui/textarea.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/ui/textarea.tsx>)

Styled multiline text input.

### [components/ui/toast.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/ui/toast.tsx>)

Toast presentation and primitives: notification body, title, description, action, close and viewport.

### [components/ui/toaster.tsx](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/ui/toaster.tsx>)

Renders notifications from useToast into the toast viewport.

Main declarations: [Toaster](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components/ui/toaster.tsx:13>).

## 11. Automated tests

### [tests/exercise-counter.test.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/tests/exercise-counter.test.ts>)

Synthetic landmark tests for angles, confidence rejection, complete repetition cycles, shallow movement, duration/range checks and pose similarity. Does not establish real-camera accuracy.

Main declarations: [baseKeypoints](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/tests/exercise-counter.test.ts:5>), [setAngle](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/tests/exercise-counter.test.ts:9>), [armsAt](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/tests/exercise-counter.test.ts:16>).

### [tests/rewards.test.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/tests/rewards.test.ts>)

Tests reward arithmetic, invalid rep counts, percentile and edge conditions.

### [tests/challenges.test.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/tests/challenges.test.ts>)

Tests challenge lookup and per-exercise completion requirements.

### [tests/validation.test.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/tests/validation.test.ts>)

Tests validation helper behavior for supported input shapes and invalid values.

## 12. Configuration, operations and maintenance

### [README.md](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/README.md>)

Project documentation and setup guidance; cross-check runtime behavior against the source when preparing interview answers.

### [package.json](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/package.json>)

Project scripts and declared dependencies. dev/build/start/lint/typecheck/test commands are defined here.

### [package-lock.json](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/package-lock.json>)

Resolved npm dependency versions/integrity data for reproducible installation. Generated by npm; not business logic.

### [next.config.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/next.config.ts>)

Standalone output, remote-image allowlist and image settings, package-import optimization, compression, console stripping, strict mode and other Next.js configuration.

### [next-env.d.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/next-env.d.ts>)

Next.js-generated TypeScript references. Framework integration, not application logic.

### [tsconfig.json](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/tsconfig.json>)

TypeScript compiler options, aliases and included/excluded files.

### [tailwind.config.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/tailwind.config.ts>)

Tailwind scan paths, theme extensions and plugins.

### [postcss.config.mjs](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/postcss.config.mjs>)

PostCSS/Tailwind CSS processing configuration.

### [eslint.config.mjs](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/eslint.config.mjs>)

Lint configuration and project linting rules.

### [vitest.config.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/vitest.config.ts>)

Vitest test configuration, including resolution settings.

### [components.json](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/components.json>)

UI-component generator configuration, aliases and styling locations.

### [middleware.ts](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/middleware.ts>)

Request authentication gate: public/static paths, protected-page redirects, API 401 responses, secure-cookie handling, request ID and response security/cache headers. APIs also authorize their own operations.

Main declarations: [isStaticAsset](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/middleware.ts:9>), [middleware](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/middleware.ts:17>), [config](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/middleware.ts:93>).

### [Dockerfile](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/Dockerfile>)

Multi-stage dependency/build/runtime image, standalone server copy, non-root user and health check.

### [docker-compose.yml](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/docker-compose.yml>)

Local service topology: Next.js app, MongoDB, Redis, persistent volumes, health checks and optional administration tools. Environment references are not actual embedded secret values.

### [mongo-init.js](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/mongo-init.js>)

First-volume-initialization script that creates an application database user with readWrite access to fitvibe when credentials are supplied.

### [vercel.json](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/vercel.json>)

Vercel function configuration; sets a maximum duration for API function paths.

### [scripts/migrate-branding.mjs](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/scripts/migrate-branding.mjs>)

One-off data migration: renames/copies legacy bajaj collections into fitvibe collections and fixes the misspelled challanges field. Running it changes the database; reading it does not.

Main declarations: [collectionExists](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/scripts/migrate-branding.mjs:26>), [migrateInPlace](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/scripts/migrate-branding.mjs:31>), [copyBetweenDatabases](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/scripts/migrate-branding.mjs:50>), [main](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/scripts/migrate-branding.mjs:76>).

### [.env](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/.env>)

Local environment variables such as service URLs and credentials. Contents intentionally not reproduced or inspected for this map.

### [.env.example](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/.env.example>)

Example environment-variable names and setup template; use local values rather than publishing secrets.

### [.gitignore](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/.gitignore>)

Files/directories Git should ignore, including generated/local content.

### [.dockerignore](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/.dockerignore>)

Files/directories excluded from Docker's build context.

### [.npmrc](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/.npmrc>)

npm installation setting; currently enables legacy-peer-deps.

### [tsconfig.tsbuildinfo](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/tsconfig.tsbuildinfo>)

Generated TypeScript incremental-build cache. Not code to study or edit.

## 13. Static assets

### [public/logo.png](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/public/logo.png>)

FitVibe logo used by navigation and authentication layouts.

### [public/login-image.avif](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/public/login-image.avif>)

Older authentication image asset; redesigned auth pages use AuthShell instead of importing it.

### [public/hero1.avif](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/public/hero1.avif>)

Existing image asset from earlier visual design; current Hero uses an inline SVG preview.

### [public/preview.png](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/public/preview.png>)

Static project preview image. Its filename alone does not imply a live tracker screenshot.

### [public/start.mp3](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/public/start.mp3>)

Static audio asset. Inspect its importer before assuming a current screen plays it.

### [public/window.svg](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/public/window.svg>)

Static SVG icon asset.

### [public/globe.svg](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/public/globe.svg>)

Static SVG icon asset.

### [public/next.svg](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/public/next.svg>)

Next.js starter-branding SVG asset.

### [public/vercel.svg](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/public/vercel.svg>)

Vercel starter-branding SVG asset.

### [public/file.svg](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/public/file.svg>)

Static SVG icon asset.

## 14. Study artifacts

### [output/pdf/FitVibe-Interview-Prep-Guide.pdf](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/output/pdf/FitVibe-Interview-Prep-Guide.pdf>)

Generated 58-page interview-preparation PDF. Documentation, not part of the running app.

### [output/pdf/source/guide.md](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/output/pdf/source/guide.md>)

Editable text source of the interview guide.

### [output/pdf/source/build_guide.py](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/output/pdf/source/build_guide.py>)

ReportLab script generating the PDF, table of contents, diagrams, source index and annotated source excerpts.

### [docs/PROJECT_FILE_MAP.md](</Users/yatinsharma/Documents/New project/ai/Fit-Vibe/docs/PROJECT_FILE_MAP.md>)

This file-by-file project map.

## Generated/internal directories

- `node_modules/`: installed third-party dependencies. Study the application imports first rather than reading every dependency source file.
- `.next/`: Next.js-generated JavaScript/CSS bundles, manifests, route output, cache and generated types. Do not manually implement features inside it.
- `.git/`: version-control history and metadata. Not runtime application code.

## Where should I edit a particular feature?

| Desired change | Primary file(s) |
|---|---|
| Home-page content or layout | `components/Landing/Hero.tsx` |
| Dashboard navigation | `components/dashboard/dashboard-navbar.tsx` |
| Login/register appearance | `components/auth/auth-shell.tsx` and the two form components |
| Which joints and thresholds count a rep | `lib/exercise-counter.ts` |
| Angle calculation or confidence checks | `lib/pose.ts` |
| Model choice and inference scheduling | `hooks/useExerciseCounter.ts`; loading in `lib/pose-engine.ts` |
| Tracking controls and guide display | `components/dashboard/live-tracking.tsx` |
| Calories, points and token formula | `lib/rewards.ts`; request persistence in `app/api/user/update/route.ts` |
| Challenge requirements/reward | `lib/challenges.ts` |
| Challenge completion logic | `lib/challenge-progress.ts` |
| Leaderboard query/cache | `app/api/getTopUsers/route.ts` |
| Session lifetime and callbacks | `lib/auth.ts` |
| OTP generation and consumption | `lib/otp.ts` |
| Product definitions | `lib/catalog.ts`; schema in `models/product.ts` |
| Purchase/balance mutation | `app/api/user/purchase/route.ts` |
| Database connection | `utils/db.ts` |

## Important implementation facts while studying

1. MoveNet estimates landmarks; `evaluateExercise()` decides whether a repetition counts.
2. The current calorie formula is still five units per rep. The guide's MET formula is a proposal.
3. The daily progress chart currently contains hard-coded data.
4. The workout update uses `tokens`, while the User schema names the balance `token`. That mismatch is a documented issue, not a fix applied by writing this map.
5. A full leaderboard page exists, but its current data query/component still shows the top five.
6. An OTP page file exists, but the working OTP flow is in the registration form and API routes.
7. The old 3D background and alternative ExerciseCreator should not be confused with the active homepage and Add Pose implementations.

## Recommended reading order

1. `app/dashboard/page.tsx` and `components/dashboard/dashboard.tsx` — understand which UI pieces are present.
2. `components/dashboard/live-tracking.tsx` — understand user controls and displayed feedback.
3. `hooks/useExerciseCounter.ts` — follow the browser lifecycle and data flow.
4. `lib/pose.ts` and `lib/exercise-counter.ts` — study the actual math and rep decisions.
5. `app/api/user/update/route.ts`, `lib/rewards.ts` and the User/Workout models — follow persistence and rewards.
6. `lib/auth.ts` and `middleware.ts` — understand authentication and protected requests.
7. Challenge, leaderboard and purchase modules — understand the remaining product flows.
8. Tests — compare intended behavior with the cases actually covered.
