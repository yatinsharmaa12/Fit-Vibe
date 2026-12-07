# 01 | Your project pitch
@part FOUNDATIONS
@refs README.md; package.json; hooks/useExerciseCounter.ts; app/api/user/update/route.ts
## The 30-second answer
FitVibe is a web fitness application that uses a camera to help users count exercise repetitions. MoveNet finds body joints inside the browser, and my application applies angle and movement rules to decide whether a repetition is complete. Users can join challenges, earn points and tokens, view a leaderboard, and redeem rewards. Next.js serves the interface and APIs; MongoDB stores durable records, while Redis supports caching and rate limiting.
## The two-minute answer
The central design decision is to separate fast movement feedback from persistent account updates. Camera frames are processed locally, so each frame does not need a network round trip or a server GPU. The browser reports completed repetitions to the backend. The backend checks the session and request shape, computes rewards using its own formula, and stores workout records. Challenges derive progress from these records. The leaderboard reads accumulated points, while purchases deduct spendable tokens.
This is a working prototype with important limits. Browser-generated counts are not independently verified. Current calories are a fixed estimate, not a personalized physiological measurement. Multi-document reward and purchase operations need stronger consistency. I would prioritize those issues before introducing expensive infrastructure.
## Q1. What problem does it solve?
It reduces the effort of manually counting workouts and connects activity to visible progress. The target experience is simple: choose an exercise, position the camera, move, receive understandable feedback, and see progress afterward. The project combines interaction design, browser ML, backend validation, and gamification.
## Q2. Did you train the AI model?
No. The application uses a pretrained pose-estimation model. The project-specific work is camera integration, interpreting landmarks, implementing a repetition state machine, explaining rejected movements, and connecting workouts to accounts and rewards. Claiming custom model training would misrepresent the implementation.
## Q3. What is the strongest engineering story?
The strongest story is the boundary between local inference and server-controlled business rules. It improves responsiveness and avoids sending video to the application server, but introduces a trust problem: a client can fabricate a count. Explain both the benefit and the limitation.
> Remember: MoveNet finds joints. FitVibe interprets movement. The backend manages persistent rewards. These are three different responsibilities.

# 02 | How to use this guide
@part FOUNDATIONS
## Read in layers
First, understand the product and draw its architecture without looking at code. Second, follow one repetition from camera to database. Third, study sessions, rewards, purchases, and failure cases. Finally, practice alternatives and scaling questions. Do not memorize every sentence. Learn the reason behind each decision.
## Labels used throughout
**CURRENT** means the behavior was found in the repository reviewed for this guide. **PROPOSED** means a suggested design that has not been implemented. **RISK** means a weakness supported by the code, not a claim that an exploit or production incident has occurred. **ILLUSTRATIVE** means an example, assumed workload, or pseudocode rather than a measured result.
The source snapshot is commit **532afbb**, reviewed on **29 October 2026**. The working application source was clean at review time. Temporary PDF files are unrelated to application behavior. Code references are relative to the Fit-Vibe repository; the appendix supplies symbol locations for navigating the source.
## Q4. How should I answer a technology-choice question?
Use five steps: state the requirement, explain the chosen tool, name a realistic alternative, identify the tradeoff, and say what evidence would make you switch. Example: "I used browser inference for immediate camera feedback and to avoid video uploads. Server inference would centralize validation, but adds bandwidth, latency and privacy costs. I would reconsider it for an explicitly opted-in, high-value verification flow."
## Q5. How should I handle a weakness?
Use: "Currently X happens. That can fail when Y occurs. I would change Z and verify it with this test." A precise limitation plus a sensible repair is stronger than claiming the system is perfect.
## Study checklist
- Explain the difference between a pose, a repetition, a workout batch and a login session.
- Draw the trust boundary around the browser.
- Trace a successful request and the failure immediately after each database write.
- Distinguish a server-calculated reward from a server-verified exercise.
- Explain what the 33 existing unit tests prove, and what they do not prove.
- Speak clearly about current behavior before discussing an improved design.

# 03 | Architecture you can draw
@part ARCHITECTURE
@refs app/page.tsx; components/dashboard/live-tracking.tsx; hooks/useExerciseCounter.ts; lib/auth.ts; lib/redis.ts; utils/db.ts
@diagram current
## Read the diagram from left to right
The browser loads the Next.js interface. Within the tracking page, camera frames go to MoveNet, landmarks go to the repetition evaluator, and completed counts update the UI. A separate HTTP request sends a workout summary to the server. Frames are not posted by this tracking flow.
Next.js route handlers authenticate the request, validate input, and access MongoDB. Redis caches leaderboard results and counts rate-limit attempts. Google is an optional identity provider. SMTP delivers verification codes and purchase confirmation emails. There is no dedicated inference server, event broker, or background worker in the inspected application.
## Q6. Is this a monolith or microservices?
It is a full-stack application with a single Next.js application deployment and external data services. Calling MongoDB and Redis separate microservices would confuse infrastructure with application service boundaries. The application can still be organized into modules without being split into independently deployed services.
## Q7. Why not start with microservices?
The current feature set does not justify distributed deployment, service authentication, versioned inter-service contracts, and additional failure handling. A modular monolith keeps changes and debugging simpler. Split a service when independent scaling, ownership, deployment cadence, or isolation becomes a real requirement.
## Q8. Which component is the source of truth?
MongoDB holds persistent accounts, workouts, products and purchases. Redis is a derived cache or coordination aid. React state is temporary UI state. A JWT identifies a session; it is not the authoritative, current token balance. Camera results are observations from an untrusted client, not an authoritative server fact.
> Interview trap: "The browser does the ML, therefore the whole application is offline." Inference can be local after assets load, but login, persistence, challenges and redemption still require backend connectivity. Durable offline synchronization is not implemented.

# 04 | Technology choices: interface and API
@part ARCHITECTURE
@refs package.json; app/layout.tsx; components/providers/page.tsx; next.config.ts
## Q9. Why Next.js 15 and React 19?
Next.js supplies routing, layouts, server rendering and route handlers in one project. React fits an interface whose state changes as reps, loading states, session data and feedback change. Public content can render on the server, while camera access belongs in client components. The exact package declarations are Next.js 15.1.11 and React ^19.0.0; a declared range is not a claim about the latest available version.
**Alternative:** React with Vite plus a separate Express or Fastify API. That gives an explicit frontend/backend boundary and independent deployment, but adds cross-origin configuration and another service. Next.js is convenient here; it is not universally faster or more secure.
## Q10. Why TypeScript?
Types connect the exercise names, state machine, API data and database models. They catch many mistakes before runtime and improve navigation while studying code. But JSON from a request remains untrusted: a TypeScript type assertion does not validate it. FitVibe therefore also has runtime checks in lib/validation.ts.
The token/tokens mismatch in a database update is a good reminder that TypeScript coverage depends on library types and how updates are constructed. A project compiling successfully does not prove every persisted field name is correct.
## Q11. Why Tailwind, Radix and Lucide?
Tailwind keeps spacing, color and responsive behavior close to components. Radix primitives support interactions such as menus and dialogs. Lucide supplies consistent icons. The alternative is CSS Modules with custom accessible components, or a larger UI framework. Accessibility still needs labels, focus behavior, keyboard checks and contrast review; installing a primitive library does not finish that work.
## Q12. Why Node.js APIs?
Most requests wait for MongoDB, Redis or SMTP, rather than doing large CPU computations. Using JavaScript on both sides reduces language switching. Heavy pose inference stays in the browser. If server-side CPU-heavy verification is added, isolate it in workers instead of blocking the API event loop.
## Other dependencies, honestly described
Framer Motion supports existing motion UI; Recharts supports charts; Nodemailer integrates SMTP; bcryptjs hashes credentials and OTPs; Vitest runs unit tests. Three.js, React Three Fiber, MediaPipe and WebGPU-related packages appear in dependencies, but their presence does not prove the main tracking path uses them. The redesigned landing page no longer imports its old 3D background.

# 05 | Technology choices: data and infrastructure
@part ARCHITECTURE
@refs models/user.ts; models/workout.ts; utils/db.ts; lib/redis.ts; Dockerfile; docker-compose.yml
## Q13. Why MongoDB with Mongoose?
Users contain profile fields and small embedded collections, while workouts are separate append-like records. That maps naturally to documents. Mongoose adds schemas, validation and model reuse. The connection helper caches a connection promise so simultaneous callers do not each open a new connection within the same process.
**Tradeoff:** Related records do not automatically enjoy relational foreign-key enforcement. Balances and purchases require careful transaction design. A flexible schema is not a reason to skip a data contract or indexes.
## Q14. Would PostgreSQL be better?
It is a credible alternative, especially if the product becomes dominated by transactions, accounting, reporting and complex joins. Users, workouts, reward ledger entries and purchases fit relational tables well. MongoDB remains reasonable for this prototype, but "fitness data is unstructured" is not a sufficient defense: many fields are highly structured. Choose based on access patterns, consistency requirements and team experience.
## Q15. Why Redis?
The current code uses it for cached leaderboard reads and distributed rate counters. It is not the authoritative wallet, a queue, or a live frame transport. A leaderboard cache reduces repeated database sorting; a shared rate counter is more coherent across app replicas than a process-local map.
**Tradeoff:** Redis adds a dependency and can add latency during connection failures. The cache falls back to MongoDB; some limiters fall back to local memory, while workout limiting allows requests when Redis fails. These are different failure policies.
## Q16. Why Docker and standalone output?
The Dockerfile has dependency, build and runner stages, runs the app as a non-root user, and copies Next.js standalone output. Compose defines the application, MongoDB and Redis, with optional administration tools. This improves repeatability but is not evidence of a production cluster, TLS termination, backups or autoscaling.
## What would you change first?
Keep the topology simple. Make reward writes reliable, add the required indexes, configure a MongoDB replica set before adding multi-document transactions, improve Redis connection handling, and establish request metrics. Adding Kubernetes before fixing money-like token consistency would solve the wrong problem.

# 06 | Repository tour and code-reading order
@part ARCHITECTURE
@refs app/dashboard/layout.tsx; components/dashboard/live-tracking.tsx; hooks/useExerciseCounter.ts; lib/exercise-counter.ts; lib/pose.ts
## Follow one feature across layers
1. Open components/dashboard/live-tracking.tsx. Find the exercise selector, the guide displayed before tracking, and the fields returned by the counter hook.
2. Open hooks/useExerciseCounter.ts. Follow camera activation, model creation, estimatePoses, evaluateExercise, registerRep and submitPendingWorkouts.
3. Open lib/pose-engine.ts. Observe that dynamic imports postpone ML JavaScript until inference is needed.
4. Open lib/pose.ts and lib/exercise-counter.ts. Read the geometry and transition rules separately from React.
5. Open app/api/user/update/route.ts. Follow session lookup, validation, daily limit, workout insert, aggregate update and challenge evaluation.
6. Open models/workout.ts and models/user.ts. Compare the fields actually written with the schema names.
7. Open tests/exercise-counter.test.ts. Run the synthetic examples mentally before changing thresholds.
## Q17. Why separate the evaluator from the hook?
The evaluator is a mostly pure calculation: input exercise, keypoints, prior state and time; output new state, score, feedback and an optional count. It can be tested without a camera, DOM or GPU. The hook owns side effects such as acquiring video, scheduling inference and sending HTTP requests. This makes failures easier to locate.
## Q18. What belongs in a component, hook and service?
A component renders and captures intent. A hook coordinates browser lifecycle and state. A domain module decides whether movement satisfies rules. A route handler controls an HTTP request. A service encapsulates business operations such as challenge progress. These are responsibilities, not rigid rules about file size.
## Q19. Why are refs used?
The video and canvas refs point to DOM elements. Counter state and submission refs hold mutable values that should survive renders without causing a render for every assignment. Visible counts and feedback use React state. Refs are useful here, but they do not persist across reloads or provide concurrency protection across browser tabs.
> Code exercise: trace one accepted squat, then change only the knee confidence to 0.1. Explain which function stops the count and why no backend request should be generated for that frame.

# 07 | TensorFlow.js versus MoveNet
@part EXERCISE TRACKING
@refs lib/pose-engine.ts; hooks/useExerciseCounter.ts
## Q20. What is TensorFlow.js?
It is the runtime and tooling used to execute numerical machine-learning operations in JavaScript. In this project it loads and runs the pose model in the browser. Think of it as the engine that can execute a model, rather than the model itself.
## Q21. What is MoveNet?
MoveNet is the pretrained pose-estimation model used by the engine. It predicts 17 body keypoints. The inspected hook selects SINGLEPOSE_LIGHTNING. Official TensorFlow documentation positions Lightning for latency-sensitive use and Thunder for higher accuracy. That is a design distinction, not a measured performance result for FitVibe. [S1]
## Q22. Does MoveNet output a rep count?
No. It returns landmarks such as shoulders, elbows, wrists, hips, knees and ankles, with coordinates and confidence scores. FitVibe computes angles and tracks a movement cycle. It also does not directly measure muscles, strength, calories, injury risk, or whether the user is truly gripping a pull-up bar.
## Current initialization, simplified from the source
```ts
const pose = await loadPoseEngine();
const detector = await pose.createDetector(
  pose.SupportedModels.MoveNet,
  { modelType: pose.movenet.modelType.SINGLEPOSE_LIGHTNING }
);
const poses = await detector.estimatePoses(video);
```
The loader imports TensorFlow.js, pose-detection and the WebGL backend, awaits tf.ready(), and shares the module-loading promise. On failure the promise is reset, allowing another attempt. Model construction still happens in the hook; caching the import promise does not mean a detector survives every stop/start.
## Q23. Why not run inference on the server?
For ordinary feedback, local inference avoids uploading frames, reduces network dependence during each movement, and distributes compute across users' devices. Server inference gives central control but introduces video transport, compute costs, retention policy and response latency. Local inference also means device capability varies and the server cannot simply trust the reported result.
> Source: [S1] TensorFlow MoveNet tutorial. See the reference appendix for the direct link. All lifecycle behavior above is from FitVibe's code.

# 08 | Camera, frames and lifecycle
@part EXERCISE TRACKING
@refs hooks/useExerciseCounter.ts; components/dashboard/pose-creation.tsx
## Q24. What happens when I press Start?
The enableDetection state becomes true. One effect requests a camera stream through getUserMedia; another loads the pose library and creates a detector. When the video is ready and a detector exists, the inference loop estimates a pose, interprets it, draws landmarks and schedules another iteration. Camera frames stay in this browser flow.
The code waits 100 ms after an iteration completes before scheduling the next one. If inference takes 40 ms, the cycle is approximately 140 ms, about 7.1 iterations per second. It is incorrect to call this guaranteed 10 FPS or to repeat a model benchmark as the app's measured frame rate.
## Q25. Why not use setInterval blindly?
If inference takes longer than the interval, calls can overlap and accumulate work. The current recursive timeout schedules after the awaited estimate finishes, which avoids that normal-loop overlap. A future implementation can use requestVideoFrameCallback where supported, with explicit in-flight protection and a maximum analysis rate.
## Q26. How are resources released?
Effects stop camera tracks, clear scheduled timers and dispose detectors when disabled or unmounted. Cancellation checks prevent late inference results from updating the UI after cleanup. Model loading also checks whether its effect was disposed before publishing the detector.
**Remaining concern:** Disposing a detector while an inference call is in progress deserves a stress test. A generation token and delayed disposal after the active call finishes can make ownership explicit. React Strict Mode is useful for exposing lifecycle assumptions during development.
## Q27. How would you improve camera UX?
Distinguish permission denied, no camera, camera already in use, unsupported environment and model-download failure. Currently the camera failure path mainly logs an error. Show a clear status, a retry action, and setup guidance. Do not request camera permission on the landing page.
## Proposed scheduling policy
Use a bounded inference loop, discard stale frames, measure inference time with a monotonic clock, and adapt analysis resolution or rate on slow devices. Rendering can be smooth even when pose inference is less frequent. Do not keep a queue of old frames: delayed feedback about past movement is worse than dropping frames.

# 09 | Landmarks and angle mathematics
@part EXERCISE TRACKING
@refs lib/pose.ts; lib/exercise-counter.ts
## Q28. Which landmarks matter?
For an elbow angle, the vertex is the elbow and the two rays point toward the shoulder and wrist. MoveNet indices are left shoulder/elbow/wrist 5/7/9 and right 6/8/10. Knee angles use left hip/knee/ankle 11/13/15 and right 12/14/16. The remaining landmarks help the overall model but do not all enter the present rep rules.
## The current calculation
```ts
const angle = Math.atan2(C.y - B.y, C.x - B.x)
            - Math.atan2(A.y - B.y, A.x - B.x);
let degree = Math.abs(angle * 180 / Math.PI);
if (degree > 180) degree = 360 - degree;
```
A, B and C are points; B is the joint whose angle is measured. atan2 gives each ray's direction, subtracting gives the angle between them, and folding above 180 degrees gives the smaller joint angle. A straight joint is near 180 degrees; a right angle is near 90 degrees.
## Q29. Why angles instead of raw pixel distances?
Angles are invariant to translating the image and to uniform resizing. The same arm can occupy a larger image without changing its angle. Raw pixel distance changes with camera distance. However, angles from a 2D projection are not invariant to turning toward or away from the camera. A rotated body can appear to have a different bend.
## Q30. How do confidence scores work?
getAngle returns null if any of its three keypoints is missing or has score below 0.4. Both sides must yield valid angles. The score is model confidence, not a calibrated probability that the exercise is correct. Skeleton drawing uses a different threshold, 0.3, so a visible dot does not guarantee that the rep rule accepts it.
## Edge cases to add
Reject coincident points or near-zero limb lengths before using atan2. Validate finite values at the evaluator boundary. Test horizontal, vertical and mirrored configurations. Test different left/right angles, not just symmetric fixtures. Geometry correctness alone cannot establish exercise correctness.

# 10 | The repetition state machine
@part EXERCISE TRACKING
@refs lib/exercise-counter.ts; tests/exercise-counter.test.ts
@diagram states
## Q31. Why remember a state?
A single frame with bent knees is not a completed squat. The person may already have been sitting when tracking began. Counting every qualifying frame would count dozens of reps while the person holds still. The state machine requires an ordered sequence: establish the start, leave it, reach the middle, and return.
## Current states in plain language
**start:** The system has not established a valid starting pose. **ready:** The start has been seen, and the next cycle can begin. **moving:** The user left the start but has not reached the required middle. **middle:** The required depth or extension was reached; now the user must return.
On success, the evaluator returns countedKey and resets to ready. A repeated frame at the starting pose does not count again. Changing exercise resets the tracking state. Low-confidence angles return early with feedback and preserve the current phase.
## Q32. What else makes a repetition valid?
The evaluator requires both sides to cross the corresponding thresholds, a minimum observed angular range, and a plausible duration. It tracks extrema of the average left/right angle. The timer starts at the first observed frame outside the starting zone, not when the user first presses Start.
## Q33. What is hysteresis?
It means using separated transition boundaries so small fluctuations do not repeatedly flip a state. Requiring a deep bend and then a much straighter return creates a wide transition band. The current implementation still lacks an explicit dwell requirement such as several stable frames or 150 ms beyond a threshold. One noisy frame can satisfy the middle condition.
## Important limitation
When required joints disappear, the code does not explicitly clear the partial rep. Time is checked again when valid angles return. A short occlusion may bridge unobserved movement; a long one eventually triggers duration rejection. A better design treats uncertain tracking as an explicit paused/invalid state and resets after a small, measured confidence gap.

# 11 | Exact exercise rules in this repository
@part EXERCISE TRACKING
@refs lib/exercise-counter.ts
| Exercise | Start and finish | Middle | Range | Duration |
| Push-up | Both elbows >160 deg | Both <90 deg | >=75 deg | 0.6-12 s |
| Pull-up | Both elbows >160 deg | Both <50 deg | >=115 deg | 0.6-15 s |
| Squat | Both knees >160 deg | Both <90 deg | >=75 deg | 0.6-12 s |
| Shoulder press | Both elbows <110 deg | Both >150 deg | >=45 deg | 0.6-12 s |
| Bicep curl | Both elbows >150 deg | Both <50 deg | >=105 deg | 0.6-12 s |
These are implementation thresholds, not clinical standards or personalized recommendations. Start/middle comparisons are strict: exactly 160 is not greater than 160. Range is measured from the average angle extrema; each side must independently meet the start and middle conditions.
## Q34. Can identical arm motion fool different exercises?
Yes. The selected exercise determines the rule. Push-ups, pull-ups and curls all rely heavily on elbow bending, with different thresholds. The current rules do not prove body orientation, hand contact, bar height or external load. Calling this automatic exercise recognition would overstate it.
## Q35. How would you make each exercise more specific?
For squats, add hip motion relative to ankles and torso direction. For push-ups, check a roughly horizontal shoulder-hip-ankle configuration plus elbow movement. For shoulder presses, check wrist elevation relative to shoulders and overhead movement. For curls, measure elbow motion while limiting upper-arm displacement. Pull-ups need body elevation relative to a stable reference, and a camera alone may not reliably detect bar contact.
These should be confidence-gated features with tests, not arbitrary extra conditions. Extra rules can reduce false counts while also rejecting valid users. Measure both effects.
## Q36. Why do some visually complete reps fail?
The threshold difference alone may be smaller than minimumRange. For example, squat angles of 162 -> 88 -> 162 cross the phase thresholds but span only 74 degrees, below the required 75. The existing tests explicitly cover this. Explain the measured rule instead of saying "the AI decided it was wrong."
> Practice: Write a four-frame sequence that counts one shoulder press, then a sequence that reaches the middle but fails the minimum duration.

# 12 | Explaining rejected reps honestly
@part EXERCISE TRACKING
@refs lib/exercise-counter.ts; hooks/useExerciseCounter.ts; components/dashboard/live-tracking.tsx
## Q37. Where does the failure reason come from?
It comes from the condition that prevented a state transition or rejected a completed cycle. There is no language model inventing the explanation. The evaluator already knows the required threshold, the observed angles, elapsed time and movement range. It returns feedback alongside the phase and optional count.
| Observation | Current explanation | Better user action |
| Low confidence | Both joints need to be visible | Reposition camera or improve lighting |
| Missing start | Start position needed | Return to the exercise start |
| Returned early | Movement too shallow | Complete the displayed movement if comfortable |
| No return yet | Complete the rep | Return to the starting position |
| Too fast | Movement too quick | Use a controlled pace |
| Too slow | Duration exceeded | Reset and start a fresh attempt |
| Insufficient range | Range below required degrees | Review measured range and camera view |
## Q38. Can we say the muscle did not move enough?
No. A keypoint model estimates visible body landmarks. It does not measure muscle activation or force. Use "The camera measured about 60 degrees of elbow movement" rather than "Your biceps did not activate." Distinguish an observation from an anatomical diagnosis.
## Proposed feedback contract
```ts
{
  code: "INSUFFICIENT_RANGE",
  observedDegrees: 60,
  requiredDegrees: 75,
  confidence: "usable",
  action: "Check the camera view and complete the movement."
}
```
This is a proposed structured result, not the current string-only API. It supports consistent wording, accessibility, localization and analytics. Feedback should prioritize one actionable problem, avoid changing every frame, and distinguish "cannot assess" from "observed movement did not meet the rule."
## Q39. How would you test explanations?
Construct known sequences for each rejection and assert the reason code and measurements, not only the rep count. Have users attempt to correct the problem using only the message. Measure successful recovery, confusing messages and false rejections. A technically correct message is not automatically understandable.

# 13 | Different users and camera angles
@part EXERCISE TRACKING
@refs lib/exercise-counter.ts; lib/pose.ts
## Q40. Can one set of thresholds work for everyone?
Not reliably. Limb proportions, mobility, clothing, device placement, perspective and occlusion all affect the observation. The current implementation uses fixed thresholds and requires both sides. A side view can improve one joint's angle while hiding the other side. That conflict should be acknowledged rather than promising angle-independent tracking.
## Proposed calibration flow
1. Ask the user to choose an exercise and a supported camera view. Show the joints that must remain visible.
2. Check lighting, whole-body coverage and stable landmark confidence before calibration.
3. Capture a short stable starting pose, then a few comfortable practice movements. Do not tell the user to push through pain to satisfy a threshold.
4. Estimate a robust start range and middle range from multiple frames, rejecting outliers. Record the camera view, chosen side and confidence.
5. Derive bounded personalized thresholds and dwell times. Keep a minimum validated movement requirement for any competitive mode.
6. Ask for recalibration after significant camera movement or persistent confidence loss. Store a calibration version with the session.
## Q41. Why not simply lower thresholds whenever someone fails?
That turns repeated failure into automatic reward eligibility and can accept almost no movement. It also hides poor camera placement. Calibration should distinguish measurement failure from mobility variation, provide explicit modes, and never silently weaken competitive scoring.
## Q42. Could we use only the visible side?
For side-view movements, a confidence-selected side can be more practical than requiring two visible limbs. Choose the side before a repetition and hold it through that repetition. Switching sides frame by frame can splice unrelated angles into a false cycle. Bilateral exercises may still require a frontal setup or separate left/right tracking.
## Personal progress versus competitive fairness
A personal accessibility mode can record progress against a user's calibrated baseline. A public leaderboard should disclose and group incompatible rule sets rather than pretending all calibrated repetitions are directly comparable. Personalized calorie estimates should not determine competitive points, because body mass then changes reward outcomes.
> Current status: no saved user calibration, view classifier, accessibility mode, or side-locking policy was found. These are design proposals.

# 14 | Better exercise-tracking architecture
@part EXERCISE TRACKING
@refs hooks/useExerciseCounter.ts; lib/exercise-counter.ts; lib/pose-engine.ts
@diagram improved
## Q43. What final design would you build next?
Keep inference in the browser for normal workouts, but split the pipeline into explicit stages: camera acquisition, quality checks, landmark estimation, confidence-aware filtering, exercise-specific feature extraction, state evaluation, feedback, and durable submission. A versioned session configuration ties calibration, model and rule versions together.
## Responsibilities of each stage
**Quality gate:** Detect missing joints and unsuitable framing. **Filter:** Reduce jitter without hiding real movement. **Features:** Convert landmarks to angles, relative displacement, torso direction and symmetry where relevant. **Evaluator:** Require a valid sequence with dwell, range and duration. **Feedback:** Explain the first relevant failure. **Sync:** Send bounded batches with stable identities and visible save status.
A simple exponential smoother can use filtered = alpha * current + (1 - alpha) * previous. A smaller alpha smooths more but delays transitions. Choose it from measured sequences, and reset after confidence loss rather than averaging unreliable points into a valid pose. The model may have internal smoothing; this proposal adds application-level controls only when measurements justify them.
## Q44. Should this run in a Web Worker?
Potentially. A worker can move heavy JavaScript off the main UI thread, but model/backend support, frame transfer cost and rendering integration must be tested. Workers do not make slow hardware fast. Start with profiling; then use transferable frames or supported offscreen processing where practical. Keep the UI thread responsible for accessible controls and current status.
## Q45. What must be versioned?
Model variant and source, feature schema, exercise-rule version, calibration version, reward policy and calorie formula version. Otherwise a historical workout becomes impossible to explain after thresholds change. Versioning is also essential for fair evaluation and rollback.
## Recommended first release of this design
Start with one well-tested exercise and supported view. Add explicit tracking-loss reset, per-side range, stable timestamps, dwell thresholds, deterministic replay tests and a persistent outbox. Expand only after collecting consented, diverse validation examples. More exercises with unreliable counts is not necessarily a better product.

# 15 | Alternative models and approaches
@part EXERCISE TRACKING
@refs package.json; hooks/useExerciseCounter.ts
## Q46. Why Lightning rather than Thunder?
The current goal is responsive feedback on ordinary devices, so Lightning is a defensible starting point. Thunder is an alternative when landmark quality is the limiting factor. Test both on the same labeled exercise clips and actual target devices; compare accepted-rep errors, latency, memory and battery behavior. A slower, more accurate landmark model may still create worse feedback if it misses temporal transitions. [S1]
## Q47. What about MediaPipe Pose Landmarker?
Google's Pose Landmarker provides 33 landmarks and world-coordinate outputs. Those can support richer pose features, but estimated 3D coordinates are not a guarantee of calibrated motion-capture accuracy. Integration, model behavior and device support still need validation. The presence of @mediapipe/pose in package.json does not mean FitVibe's main hook uses it. [S2]
## Q48. What about ONNX Runtime or a custom classifier?
ONNX Runtime Web is a possible execution alternative when a selected model is available in a suitable format and its operators are supported. That is a runtime choice, not a repetition-counting policy. A temporal classifier could consume landmark sequences to recognize movements, but it needs a labeled dataset, evaluation by subject and camera setup, and explanations for uncertain predictions.
## Q49. Why use rules before training a new model?
Rules are transparent, inexpensive to iterate, and easy to unit test. They work best for a small set of constrained movements. Their weakness is brittleness outside the supported views and body patterns. A learned temporal model may handle more variation but introduces data collection, bias, versioning, retraining and interpretability costs.
## Proposed comparison experiment
Use the same consented test set for each candidate. Split by person, not by random frames from the same person, to avoid leakage. Measure count error per set, false acceptance, false rejection, time to feedback, confidence gaps and device resource use. Stratify by camera view and device class. Choose the simplest approach that meets the product target.
> Differentiate honestly: FitVibe's product integration and explainable counting flow are its design contribution. Do not claim the pretrained pose model is unique to FitVibe or that the app outperforms competitors without a benchmark.

# 16 | Custom poses and similarity
@part EXERCISE TRACKING
@refs components/dashboard/pose-creation.tsx; lib/pose.ts; app/api/user/addPose/route.ts; app/api/user/getPoses/route.ts
## Q50. What happens when a user saves a pose?
The pose-creation screen loads the inference runtime after an image is selected. It estimates landmarks from that image, displays the result, and can submit the keypoints to the server. The server associates the pose with the authenticated user. The inspected storage flow saves landmarks rather than the uploaded image itself.
## How the current similarity calculation works
Both poses must contain 17 finite points. normalizePose finds each pose's minimum and maximum x and y, then rescales coordinates into its own bounding box. poseSimilarity compares corresponding reliable points, averages their Euclidean distances, and converts that distance to a clamped 0-100 score. At least six points must be reliable on both sides.
```ts
similarity = clamp(round((1 - averageDistance * 2) * 100), 0, 100);
```
This formula is a heuristic score. It is not a statistical confidence percentage, and a score of 80 does not mean "80% correct form."
## Q51. What are the weaknesses?
Independent width and height normalization can distort proportions. Low-confidence outlier coordinates still influence the bounding box. Mirror handling and rotation alignment are not explicit. Six reliable points can omit the joints most important to a particular exercise. Two poses can look similar while having different depth or meaning.
## Q52. How would you improve it?
Anchor coordinates to a stable pelvis or shoulder center; normalize by a robust body scale; compare relevant angles and selected distances; weight by confidence; define mirror policy; require important landmarks. Score uncertainty separately from similarity. Test translation, scaling, cropping, reflection and camera rotation.
The save API aims to limit poses to 50 per user, but checks length before a separate push, so simultaneous requests can exceed the limit. Move the condition into the database update or use a separate bounded collection strategy.
## Important distinction
A static pose match is not a full exercise repetition. The current custom-pose path displays similarity and is excluded from supported-exercise workout reward submission. Do not present saved poses as a general custom exercise training system.

# 17 | Calories: what the code actually does
@part REWARDS AND DATA
@refs lib/rewards.ts; app/api/user/update/route.ts; tests/rewards.test.ts
## Q53. How are calories calculated today?
CURRENT: calculateWorkoutReward accepts an integer repetition count between 1 and 1000. It sets calories to reps * 5, points to calories / 5, and tokens to reps * 10. Therefore the effective rules are 5 calorie units, 1 point and 10 tokens per accepted submitted repetition.
```ts
const calories = reps * 5;
return {
  calories,
  points: calories / 5,
  tokens: reps * 10,
};
```
For 20 submitted reps, the function returns 100 calories, 20 points and 200 tokens. That is a calculation example, not a credible measurement of the user's energy expenditure. The implementation does not read weight, active duration, external load, heart rate or exercise intensity.
## Q54. Why is a fixed calorie-per-rep number weak?
Two people can complete the same count with different body mass, pace, rest time and resistance. A squat and a curl are also not interchangeable physiological workloads. A pose model observes joint locations, not oxygen consumption or metabolic energy. Calling this estimate personalized or medically accurate would be wrong.
## Q55. Should points be derived from calories?
Prefer separate policies. Calories are an uncertain personal estimate; points are a game rule. If the same fair workout gives more competitive points to a heavier user solely because their estimated calories are higher, the leaderboard changes meaning. Keep points tied to clearly stated activity rules, and label calories as an estimate.
## Migration concern
Do not silently mix old reps * 5 records with a new formula in an unexplained total. Store a calculation version and method, retain historical values, and show which records have estimates from the older method. A recomputation needs the historical duration and weight, which current workout records do not contain.
> Interview answer: "The current calorie field is a placeholder heuristic. My next design uses active duration, a documented activity-intensity assumption and optional body mass, while keeping competitive rewards separate."

# 18 | A better calorie design you can implement
@part REWARDS AND DATA
@refs models/workout.ts; models/user.ts; lib/rewards.ts; hooks/useExerciseCounter.ts
## Proposed estimation contract
A conventional MET-based gross estimate is:
```text
kcal = MET * 3.5 * bodyMassKg / 200 * activeMinutes
```
MET describes an activity's energy cost relative to a conventional resting reference. The Compendium supplies activity descriptions and MET values; choose a matching category and population rather than inventing a precise MET for every rep. The conversion is an approximation, not individualized calorimetry. [S3]
For an ILLUSTRATIVE 70 kg adult, assumed MET 5 and 10 active minutes: 5 * 3.5 * 70 / 200 * 10 = 61.25 kcal gross. The MET 5 here is an example assumption, not a validated assignment to all FitVibe exercises. Net activity energy would subtract the resting component, approximately using MET - 1, and must be labeled differently.
## Q56. Which duration should be used?
Count activity intervals, not time with the browser tab open. Define active, resting, paused, lost-tracking and finished states. Accumulate time only under the chosen active-state policy, using monotonic timestamps. A rejected rep can still involve energy expenditure, so calories should not necessarily become zero because a movement failed a counting rule. Keep activity estimation and rep eligibility distinct.
## Q57. What new fields are needed?
PROPOSED workout fields: activeMs, pausedMs, intensityCategory, activityCode, weightKgSnapshot, calorieMethod, formulaVersion and estimatedKcal. Make mass optional with an explicit "estimate unavailable" state if absent. A user's later profile change should not silently rewrite historical calculations.
## Proposed pure function
```ts
function estimateGrossKcal(met: number, kg: number, activeMs: number) {
  if (![met, kg, activeMs].every(Number.isFinite)) throw Error("Invalid input");
  if (met <= 0 || kg <= 0 || activeMs < 0) throw Error("Invalid range");
  return met * 3.5 * kg / 200 * (activeMs / 60000);
}
```
This is illustrative, not a patch already applied. The server should validate product-specific plausible limits and compute the result from the recorded inputs. Do not trust a client-supplied calorie total. Tests should cover unit conversion, zero time, fractional durations, invalid values and formula versioning.

# 19 | Workout submission and idempotency
@part REWARDS AND DATA
@refs hooks/useExerciseCounter.ts; app/api/user/update/route.ts; models/workout.ts
## Q58. When does the client save a workout?
The hook compares current counts with lastSubmittedRef and sends only the difference for each supported exercise. It schedules submission three seconds after count changes settle. This is a debounce, not a guaranteed save every three seconds. Continuous reps can keep resetting the timer. Navigation before the timer fires can lose unsent progress because the counts are only in memory.
## Current server sequence
Authenticate -> rate limit -> parse and validate -> aggregate today's reps -> calculate reward -> insert Workout -> increment User totals -> evaluate challenges -> invalidate leaderboard cache -> respond. The client sends exercise, reps and a clientWorkoutId. The server does not accept points or tokens from the request as authoritative.
## Q59. What is idempotency?
Repeating the same logical request should not apply the business effect twice. Workout has a unique index on user + clientWorkoutId. A duplicate-key error returns "already recorded." This blocks duplicate records only if the retry reuses the same ID.
The current hook generates crypto.randomUUID() inside each submission attempt. If the server committed but the response was lost, a later attempt can receive a new ID and create a second workout. The database constraint is useful, but the client lifecycle does not yet provide reliable retry identity.
## Proposed durable outbox
Create the batch ID once when sealing a batch. Persist its exact payload in IndexedDB, show it as pending, retry with the same ID and remove it only after acknowledgement. Use bounded periodic flushes plus a final save action. Make a session ID and sequence number explicit. The backend should reject reuse of an ID with a different payload and return the original result for a genuine retry.
## Q60. Is a UUID proof that the workout is valid?
No. It identifies a request; an attacker can create unlimited new UUIDs. Authentication, rate limits, plausibility checks and fraud policy are separate. Idempotency solves accidental repetition and retry behavior, not truthfulness of a camera claim.
> Failure exercise: response lost after commit. Describe what the current client does and how a stable pending batch changes the result.

# 20 | Reward consistency and a real code defect
@part REWARDS AND DATA
@refs app/api/user/update/route.ts; models/user.ts; models/workout.ts
## Q61. What concrete issue did the code review find?
The User schema names the spendable balance **token**, singular. The workout update currently increments **tokens**, plural. Challenge awards and purchases use token. With typical strict Mongoose updates, an unknown update field can be stripped, so ordinary workout token rewards may not reach the intended balance. This is a source-level mismatch; its exact stored effect should be confirmed with an integration test.
```ts
// Current workout route:
$inc: { calories: reward.calories,
        points: reward.points, tokens: reward.tokens }
// Intended balance field in the User schema:
token: { type: Number, default: 0, min: 0 }
```
Do not hide this in an interview. Explain the mismatch, correct the field in a dedicated fix, and add a test that submits a workout and checks persisted balances. Unit-testing calculateWorkoutReward alone cannot catch a wrong database field name.
## Q62. Why is the two-write sequence risky?
A workout is inserted before user totals are incremented. If the second write fails, the event exists but the balance is not updated. A retry using the same ID returns early as a duplicate, so it does not repair the missing increment. A fresh ID can duplicate the event. This is an atomicity gap, independent of the naming bug.
## Proposed transaction boundary
Within one MongoDB transaction, reserve any daily allowance, insert the unique workout event and update the user's balance or ledger. Commit before returning success. Handle duplicate IDs by retrieving the original result. Production transactions require a supported replica-set or sharded deployment; the current Compose MongoDB configuration does not establish a replica set. [S4]
## Q63. Why keep both workout history and totals?
The event history supports auditing and recomputation; totals make reads inexpensive. These are denormalized views and must stay consistent. A reconciliation job should compare ledger-derived sums with cached totals and flag differences. A ledger with explicit credits, debits and reversals becomes valuable when tokens have real redeemable value.
> Scope note: this guide documents the issue and proposed repair. Creating this PDF did not modify application reward code.

# 21 | Challenges and concurrent completion
@part REWARDS AND DATA
@refs lib/challenges.ts; lib/challenge-progress.ts; app/api/user/challenges/route.ts
## Q64. How does a challenge work?
Definitions live in lib/challenges.ts. The four tiers require 5, 10, 20 or 30 reps of every supported exercise, with token rewards 100, 250, 500 and 1000. Starting a challenge stores its ID and server start time in the user document. Progress sums matching workout records since that start time.
Completing five total reps is not enough for the five-rep challenge: it requires five of each of the five exercises. The server's every() check is the authoritative completion rule, rather than a client-supplied completed flag.
## Q65. How does the code avoid awarding a challenge twice?
It uses a conditional findOneAndUpdate matching an embedded challenge with no completedAt. The update sets completedAt and increments token in the same user document. Only a matching uncompleted challenge is awarded. This is a good use of a single-document atomic update.
```ts
filter: { _id: userId, challenges: { $elemMatch: {
  _id: challengeEntryId, completedAt: { $exists: false }
}}}
update: { $set: { 'challenges.$.completedAt': now },
          $inc: { token: definition.reward } }
```
This excerpt is shortened for explanation. It does not make the preceding workout insert and user-total update atomic.
## Q66. Are the displayed time limits enforced?
No enforcement was found. Definitions contain text such as "5 minutes", but progress queries use a lower time bound and no expiration deadline. The UI promise and backend rule therefore differ. Add a server endsAt and explicit expiry policy if the challenge is meant to be timed; otherwise rename the label as a suggested duration.
## Other important behavior
The same workout can contribute to multiple active challenges. That may be intentional, but should be a documented product rule. Completion evaluation catches and logs its errors, so a workout can succeed while its challenge reward is delayed or absent. A reliable reconciliation path or outbox-triggered evaluator would make recovery explicit.
## Scaling improvement
Avoid repeating a full workout aggregation separately for every active challenge. Share bounded reads, use incremental counters, and periodically reconcile against source events. Incremental progress must still be idempotent for replayed workout events.

# 22 | Leaderboard, ranking and fairness
@part REWARDS AND DATA
@refs app/api/getTopUsers/route.ts; app/api/getCurrUser/route.ts; components/dashboard/leaderboard.tsx; lib/rewards.ts
## Q67. How does the leaderboard work today?
The top-users route sorts users by points descending and createdAt ascending, takes five, and caches the mapped result for 60 seconds. The response includes a stable database ID for React keys. User names are display values, not unique identities; two people named Yatin Sharma must remain separate rows.
The full leaderboard page currently reuses a component and API limited to five entries. A full-page route is not proof of a paginated, all-user leaderboard.
## Q68. What happens when scores tie?
The top list uses account creation time as a secondary order. The personal rank endpoint counts users with strictly greater points and adds one. Thus equal scores receive the same personal rank, while the list displays sequential row numbers. These two notions can disagree. Define competition rank, dense rank or ordinal position explicitly and display it consistently.
## Q69. How is percentile calculated?
It is the percentage of users with strictly fewer points. With 100 users and 80 below this user, the result is 80%. Ties are not counted as lower. It is not the same as 100 minus rank percentage, and a top user does not automatically receive 100 because the denominator includes that user.
## Proposed scaling and fairness policy
Add an index aligned with the score sort, validate it with explain(), and use cursor pagination with a deterministic tie-breaker such as points, createdAt and _id. A Redis sorted set can support fast rank updates later, but MongoDB or a durable ledger must remain the recovery source. Decide how equal scores are represented rather than relying on a sorted set's incidental member ordering.
Separate seasons from all-time totals. Define eligible exercises, scoring versions, daily caps and treatment of accessibility modes. Resolve suspicious scores with an appeal path. Do not call the leaderboard fraud-proof while counts originate from editable browser code.
> Example question: "Why not put names in a Redis sorted set?" Because names can change and collide. Store stable user IDs, then join display data.

# 23 | Reward redemption and wallet design
@part REWARDS AND DATA
@refs app/api/user/purchase/route.ts; app/api/user/sendEmail/route.ts; models/purchase.ts; models/product.ts
## Q70. Can the client choose the reward price?
The purchase route accepts a product identifier, loads the active product from MongoDB, and uses its stored price. It does not trust a posted price or balance. This is the correct trust boundary for redemption.
The balance deduction is conditional: find the authenticated user whose token balance is at least the price, then decrement it atomically. Two concurrent requests cannot both spend a balance that only covers one purchase through this operation alone. A separate read followed by an unconditional decrement would be weaker.
## Q71. Is the entire purchase atomic?
No. Deduction happens before Purchase.create(). If record creation fails, tokens may have been deducted without a purchase receipt. There is also no purchase idempotency key, so a retry can create a second purchase when enough tokens remain. An atomic balance update does not make the whole workflow atomic.
## Proposed purchase transaction
Validate the product -> resolve a stable purchase request ID -> check an existing receipt -> conditionally debit -> insert purchase and ledger entry -> insert email outbox event -> commit. Send email after commit from a retryable worker. Keep the transaction short; do not hold it open while waiting for SMTP.
## Q72. Can email be sent exactly once?
Not generally with a simple database flag and SMTP. The current endpoint checks emailSentAt, sends, then saves the timestamp. Two concurrent requests can send twice; a crash after SMTP success but before the timestamp creates retry ambiguity. A unique delivery job and provider-supported idempotency can reduce duplicates. Define at-least-once delivery and make duplicate confirmations harmless.
## Q73. What about actual fulfillment?
A purchase record and an email promising delivery are not an inventory, shipping or fulfillment system. The inspected app does not establish delivery integration. For real rewards, add stock reservation, fulfillment states, cancellations, refunds, audit trails and support ownership. Use explicit statuses instead of marking every accepted redemption "completed" if external fulfillment remains pending.

# 24 | Data model and indexes
@part REWARDS AND DATA
@refs models/user.ts; models/workout.ts; models/product.ts; models/purchase.ts; models/otpModel.ts
| Model | Purpose | Important constraint |
| User | Profile, points, token, calories, challenge entries, custom poses | Unique normalized email |
| Workout | User, client ID, exercise, reps and reward snapshot | Unique user + clientWorkoutId |
| Product | Catalog slug, price, description, active state | Unique slug |
| Purchase | User, product, price snapshot, status and email timestamp | User + createdAt index |
| Otp | Email, hash, expiry, attempts | TTL on expiresAt; email/time index |
## Q74. Why separate workouts but embed challenges?
Workouts grow over time and need history queries, so a separate collection is sensible. A small set of challenge memberships is convenient inside the user document and allows atomic completion plus balance increment. Embedded arrays should remain bounded. If memberships become large or independently queried, move them to a separate collection with a unique user/challenge identity.
## Q75. Are the current indexes sufficient?
No evidence establishes that. Workout has a user index, a unique user/client ID index, and user/exercise/createdAt. A query filtering user and time but not exercise may benefit from user/createdAt because the existing compound ordering has exercise in the middle. The top-user score sort also lacks a declared corresponding index in the inspected User schema.
Use representative data and explain() to examine index scans, keys examined, documents examined and in-memory sorts. Indexes accelerate reads but add write cost and storage. Do not add every possible combination without a workload.
## Q76. Does unique: true validate input?
It declares a database index requirement, not a friendly pre-insert validation guarantee. The route should handle duplicate-key errors. Deployment must ensure the index actually exists. Concurrent requests can both pass a preliminary existence check, so the unique database constraint is still necessary.
## Future retention choices
Keep enough event history to explain balances and resolve disputes. Define deletion, anonymization and retention policies rather than storing every frame or keypoint forever. Saved custom poses can be sensitive movement-related data even though they are not raw video. Limit access and collect only what the feature needs.

# 25 | Login flow and session cookies
@part SECURITY
@refs lib/auth.ts; middleware.ts; app/api/auth/[...nextauth]/route.ts; components/providers/page.tsx
## Q77. What happens during password login?
The form calls NextAuth signIn with credentials. authorize normalizes the email, retrieves the user with the password hash explicitly selected, and compares the submitted password with bcrypt. On success it returns identity fields. JWT and session callbacks expose the user ID and a points snapshot to the session.
The configured session strategy is jwt with maxAge of 30 days. NextAuth v4 manages the session cookie; FitVibe does not implement a separate custom cookie writer. Default library behavior uses an encrypted JWT session cookie, with HttpOnly and SameSite controls and secure-cookie behavior tied to HTTPS configuration. Verify actual deployed headers because environment and proxy configuration matter. [S5]
## Q78. What is stored where?
The browser stores the session cookie. The server secret lets NextAuth process the token. SessionProvider makes client-safe session information available to components. MongoDB stores the actual account and balances. The token's points field can become stale because a workout update does not automatically rewrite that claim.
## Q79. What do HttpOnly, Secure and SameSite mean?
HttpOnly prevents ordinary page JavaScript from reading the cookie. Secure restricts transmission to HTTPS. SameSite influences when the browser sends a cookie on cross-site requests. These controls address different risks. HttpOnly does not stop malicious JavaScript already running in the page from making authorized actions.
## Q80. Does closing the browser log the user out?
Not necessarily. A 30-day persistent authentication policy differs from a browser-session-only cookie. Expiry and renewal depend on NextAuth's behavior and request activity. Describe the configured maximum age rather than promising an exact logout instant without checking emitted cookies and session renewal.
## Middleware's role
Middleware redirects unauthenticated protected-page requests and returns 401 for protected APIs. It uses getToken with a secure-cookie choice based on the request protocol. Route handlers also call getSessionUser, which reloads the account. This second check is important: hiding a page or protecting navigation alone does not authorize a data mutation.

# 26 | Authentication is not authorization
@part SECURITY
@refs lib/auth.ts; app/api/user/purchase/route.ts; app/api/user/sendEmail/route.ts; app/api/user/updateUserProfile/route.ts
## Q81. What is the difference?
Authentication asks "Who is making this request?" Authorization asks "May that person perform this operation on this resource?" A logged-in user must not be able to send a purchase confirmation for someone else's purchase or update someone else's profile.
FitVibe derives the user from the session rather than trusting a posted user ID for workouts and purchases. The email endpoint looks up a purchase with both its ID and the authenticated user's ID. That ownership filter is more important than whether the ID is difficult to guess.
## Q82. Why use cookies rather than localStorage for the session?
The current library-managed cookie flow avoids exposing the bearer session value to ordinary JavaScript storage APIs. Browser cookies are attached automatically, which makes CSRF a separate design consideration. localStorage is simple but readable by injected page JavaScript. Neither storage choice removes the need to prevent XSS and validate server actions.
## Q83. Does NextAuth protect every custom API from CSRF?
Do not assume so. NextAuth supplies CSRF defenses for its own authentication endpoints. FitVibe's custom workout, purchase and profile routes are separate handlers. They should explicitly evaluate trusted Origin/Host, allowed content types and, where appropriate, CSRF tokens. SameSite cookies reduce some cross-site scenarios but are not a blanket authorization policy. [S6]
## Q84. What happens after a password change?
The profile route verifies the current password for accounts that already have one, hashes the replacement and saves it. No explicit all-device session revocation was found. With long-lived JWT sessions, a stolen token may remain useful unless a revocation/version check or shorter lifetime policy is added.
## Proposed session hardening
Use HTTPS, consistent secrets across replicas, an explicit session-version or revoked-session strategy, reauthentication for sensitive changes, and conservative client-safe session fields. Model account linking carefully: Google identity and email-based local identity need clear rules, especially before permitting a social-login account to add credentials. Do not implement account merging solely on an unverified email claim.

# 27 | Registration, OTP and password handling
@part SECURITY
@refs app/api/auth/register/route.ts; app/api/auth/send-otp/route.ts; app/api/auth/verify-otp/route.ts; lib/otp.ts; models/otpModel.ts; lib/validation.ts
## Q85. How is an OTP generated and checked?
issueOtp uses crypto.randomInt to generate a zero-padded six-digit code, hashes it with bcrypt cost 10, removes older records for the email, and stores an expiry five minutes ahead. Verification rejects expired records and those with at least five failed attempts. A successful match deletes the record and only succeeds if that deletion wins.
The TTL index eventually removes expired documents, but verification also checks expiresAt immediately. Database TTL cleanup is not a precise timer, so application-level expiry validation is essential.
## Q86. What does hashing protect?
The database does not store the ordinary password or OTP as plaintext. bcrypt is deliberately expensive to evaluate. Hashing is not encryption: there is no intended decrypt operation. A six-digit OTP has a small search space, so expiry, attempt limits and rate limiting remain essential even with hashing.
## Q87. Is successful OTP consumption fully race-safe?
The successful delete condition means only one competing deletion reports consumption. But read/check/increment of failed attempts is not one atomic reservation, so concurrent incorrect guesses can race against the attempts limit. Concurrent issuance also uses delete then create rather than a single unique upsert. Treat these as integration-test targets, not as solved by the presence of a hash.
## Q88. Why can verification followed by registration fail?
The standalone verify-otp endpoint consumes the code. Registration also calls verifyAndConsumeOtp. If a client verifies first and then posts the same code to register, the second operation finds nothing. The current registration form sends the code directly to register, so preserve that flow or design a short-lived registration proof explicitly.
## Development fallback
In non-production, failed or missing SMTP can return devOtp and log the code. This is useful locally but must not be enabled in a deployed production environment. Do not copy logs containing credentials or codes into interview materials.
## Password policy limitation
The validator enforces length >=8 and uppercase, lowercase and digit presence. It does not establish a complete modern password policy, compromised-password screening or a maximum byte bound appropriate for bcrypt. Discuss those as improvements; do not mistake composition rules for comprehensive account security.

# 28 | Security threat model and abuse limits
@part SECURITY
@refs lib/rate-limit.ts; lib/api.ts; middleware.ts; app/api/user/update/route.ts
## Q89. What are you protecting?
Account access, private profile and pose data, integrity of points and token balances, redemption value, and service availability. Important attackers include unauthenticated bots, authenticated users manipulating requests, malicious scripts in the browser, and concurrent requests exploiting races.
| Threat | Existing control | Remaining concern |
| Fake reward amount | Server calculates reward | Rep count itself is still client supplied |
| Spend another account's balance | Session-derived user | Sensitive session theft still matters |
| Overspending | Conditional atomic decrement | Purchase record is a separate write |
| Replayed workout ID | Unique compound index | Client may create a new ID on retry |
| OTP guessing | Hash, expiry, attempts and limits | Concurrent attempt accounting needs testing |
| Input manipulation | Runtime validation | Payload size and route coverage need audit |
## Q90. What rate limits exist?
Workout submission: 60 per minute per user/IP combination. Purchases: 20 per 600 seconds. OTP requests: five per IP and three per email per 600 seconds. Registration: ten per IP per hour. OTP verification: ten per IP per 300 seconds. Profile updates: ten per user per 600 seconds. These are code values, not measured optimal limits.
## Q91. What does failClosed actually mean here?
Despite the option name, Redis failure with failClosed true falls back to an in-process limiter; it does not reject every request. With false, the function allows the request. Local fallback cannot enforce a single global limit across replicas. A true security-critical fail-closed policy would return service unavailable when shared enforcement cannot be trusted.
## More precise hardening
The fixed-window Redis limiter uses INCR and then EXPIRE as separate operations; use a script or atomic pattern to avoid an unexpired counter after a failure. Validate trusted proxy headers before using x-forwarded-for. Add credential-login abuse controls, since no explicit limiter was found in authorize. Add security headers and a tested content security policy without breaking model asset loading.
> Security interview rule: state what each control prevents and what it does not. Rate limits constrain volume; they do not prove a workout happened.

# 29 | Anti-cheat and the client trust boundary
@part SECURITY
@refs app/api/user/update/route.ts; hooks/useExerciseCounter.ts; lib/rewards.ts
## Q92. Can someone submit fake reps without using the camera?
An authenticated user can construct the expected request body. The server validates exercise and rep count, but does not independently replay frames or verify the physical action. The daily cap and per-request limit reduce abuse volume; they are not proof of genuine exercise.
## Q93. Would signing the payload in JavaScript fix this?
No, not if the signing secret or logic is available to the attacker-controlled client. A signature can authenticate a trusted device or server-issued protocol element, but cannot magically prove that browser code observed real movement. Obfuscation is not a trust boundary.
## Proposed layered defenses
Issue a server-side workout session with an expiry, exercise rules and an allowed sequence. Accept bounded batches with elapsed time, rule version and stable IDs. Reject impossible server-time rates, replayed sequences and inconsistent duration totals. Analyze unusually repetitive patterns. Keep detailed evidence collection opt-in and minimal, and disclose what is sent.
A malicious client can fabricate plausible telemetry too. If rewards become valuable enough to justify stronger verification, consider explicitly opted-in sample review, trusted wearable integrations or supervised competitions. Each changes cost, accessibility and privacy. There is no honest claim of perfect browser-only anti-cheat.
## Q94. Why not upload every video?
It increases bandwidth, storage, consent and privacy obligations, and still needs robust detection against replay or staged footage. It also removes a major benefit of the present architecture. Use risk-based verification instead of collecting sensitive data merely because it might be useful someday.
## Daily-cap race in the current code
The route reads today's aggregate then inserts a workout. Two concurrent requests can both see remaining capacity and collectively exceed 2000 reps. Use an atomic per-user/day allowance reservation, coupled to the workout transaction. Define the day explicitly; the current query uses UTC midnight, not the user's local midnight.
> A good answer: "I can reduce fraud and detect suspicious patterns, but I cannot treat client telemetry as cryptographic evidence of physical exercise."

# 30 | Performance and navigation latency
@part RELIABILITY AND SCALE
@refs components/Landing/Hero.tsx; components/providers/page.tsx; lib/pose-engine.ts; app/dashboard/loading.tsx; components/dashboard/dashboard-navbar.tsx
## Q95. What performance changes were actually made?
The landing page no longer imports the heavy Three.js hero. Its main content is server-rendered. A provider's mounted-only guard was removed so the entire page is not hidden until client JavaScript mounts. TensorFlow imports are deferred until tracking starts or a pose image is selected. Dashboard navigation has intent prefetching and a route loading placeholder.
Earlier development inspection showed route chunks shrinking from roughly 11 MB to 0.6 MB for home and 50 MB to 7.4 MB for dashboard. These were unoptimized development chunk observations, not production transfer sizes, user-perceived latency measurements, or a controlled benchmark. Do not turn them into a "90% faster" claim.
## Q96. Does lazy loading remove the work?
No. It moves the cost to when the feature is needed and avoids charging unrelated page visits for ML code. First tracking startup still needs library/model readiness. Provide loading feedback, consider safe model-asset caching, and measure cold and warm starts separately.
## Q97. Why can development navigation still pause?
Next.js development mode compiles routes on demand and includes development tooling. The first route visit can therefore be slower than subsequent visits. A production performance assessment must use an optimized build, a realistic device and network, and an isolated output directory or stopped dev server so builds do not overwrite live assets.
## Measurement plan
Measure route-click-to-visible-content, loading-feedback delay, API p50/p95, initial JS transfer, hydration cost, model-ready time, inference duration and frame-to-feedback time. Separate CPU, GPU, network and database delays. Use browser profiling and request timing before choosing an optimization.
## Q98. Is a skeleton a speed improvement?
It improves feedback and perceived responsiveness; it does not make a database query faster. Prefetch can move work earlier, while lazy loading reduces initial work. Explain these different effects instead of grouping every UI change under "low latency."

# 31 | Caching, outages and stale data
@part RELIABILITY AND SCALE
@refs lib/redis.ts; lib/rate-limit.ts; app/api/getTopUsers/route.ts; app/api/user/update/route.ts
## Q99. What is cache-aside?
The application asks Redis for a value. On a miss it loads MongoDB, writes the result with a TTL, then returns it. Workout updates invalidate leaderboard keys. The current cache key is versioned for the response shape so old cached rows without user IDs are not reused.
## Q100. What happens if Redis is unavailable?
getCached catches the error and calls the underlying fetch function, preserving availability when MongoDB is healthy. But connection attempts and retries can add delay before fallback. Also, if MongoDB succeeds but the Redis set fails, the catch path calls fetchFn again, causing a second database read. Split cache read, origin fetch and cache write error handling to avoid that redundant work.
## Q101. Can invalidation still return stale results?
Yes. A reader can miss the cache, read an older database state, then write it after a writer invalidated the key. TTL bounds the stale period but does not eliminate the race. Choose acceptable staleness for the leaderboard; use versions or ordered event updates if tighter guarantees are required. Wallet authorization must read authoritative state, not a stale cache.
## Redis connection improvement
The helper checks isOpen but does not cache a single in-flight connection promise like the MongoDB helper. Concurrent startup calls can create multiple clients. Add one connection attempt per process, a bounded retry policy and a short circuit-breaker interval during outages. Observe connection failures separately from cache misses.
## Q102. What is a cache stampede?
Many requests miss simultaneously and all query the database for the same value. Single-flight loading, TTL jitter or stale-while-revalidate can reduce that burst. Avoid implementing a distributed lock prematurely; first measure request volume and origin cost.
## Availability decisions
A stale leaderboard is often tolerable. An unverified token debit is not. Cache fallback and purchase safety should use different policies. Good system design specifies what can be stale, what can fail open and what must remain strongly checked.

# 32 | Scaling with numbers, not slogans
@part RELIABILITY AND SCALE
@refs docker-compose.yml; utils/db.ts; lib/challenge-progress.ts; app/api/getCurrUser/route.ts
## Q103. What changes with 10,000 simultaneous users?
Start with workload assumptions. If 10,000 active clients each send one workout batch every 30 seconds, the average is about 333 submissions per second. That is an illustrative load, not FitVibe's current measured capacity. If each performs inference locally at eight frames per second, those 80,000 frame analyses per second are distributed across devices, not sent to the application server.
Each submission may still trigger several database operations and challenge aggregations. CPU distribution does not make persistence free. At 333 submissions per second, an extra five origin queries per request means roughly 1,665 additional queries per second before considering reads and authentication.
## Q104. What should scale first?
Measure database query time, connection counts and challenge evaluation cost. Add suitable indexes and bounded queries. Scale stateless Next.js instances behind a load balancer with consistent authentication configuration. Use shared Redis for global coordination, while remembering its fallback policy. Limit each app instance's database pool to fit the total connection budget.
## Q105. When would you add a queue?
For retryable side effects such as confirmation emails, analytics, leaderboard materialization and reconciliation. Keep acceptance and balance consistency in a reliable transactional core. An outbox record committed with the business write prevents "database committed but enqueue failed" from losing an event. A queue adds operations and duplicate handling; it is not needed for every HTTP request.
## Example storage estimate
At 100,000 users with 20 stored workout batches per day, the system creates two million workout records daily. At an assumed 500 bytes of logical payload each, that is about 1 GB/day before indexes, replication and storage overhead. Actual BSON and index sizes must be measured. Batch size and retention policy strongly influence cost.
## Q106. Would WebSockets solve this?
They can push live leaderboard changes, but do not improve browser pose accuracy or database atomicity. Polling or refresh is often sufficient for the prototype. Add push transport only for a clear freshness requirement, with authentication, reconnect behavior and fan-out cost considered.

# 33 | Deployment, observability and operations
@part RELIABILITY AND SCALE
@refs Dockerfile; docker-compose.yml; app/api/health/route.ts; lib/logger.ts; middleware.ts; next.config.ts
## Q107. What does the health endpoint prove?
/api/health returns status ok. It proves the route can respond, not that MongoDB, Redis or email are functioning. Separate liveness (should the process be restarted?) from readiness (should it receive traffic?). Do not restart the whole app just because an optional cache is temporarily unavailable.
## Q108. What would you monitor?
HTTP latency and error rate by route; database failures and slow queries; Redis hit rate and connection failures; accepted versus duplicate workouts; balance reconciliation mismatches; purchase failure stages; email retry age; and client-side model startup and inference duration. Avoid collecting raw video as observability data.
The repository has a JSON logging helper and middleware generates x-request-id. That does not establish end-to-end tracing: the generated ID must be propagated into request context and included in service logs. Some messages still use console directly, and production removes console.log except error/warn, so verify which informational events survive compilation.
## Q109. What needs attention before a production deployment?
Use HTTPS and correct proxy/canonical URL settings; manage secrets outside the source tree; configure backups and test restore; use least-privilege database credentials; verify required unique indexes; pin reproducible dependencies; and establish rollback. Compose binds database/admin ports to loopback, but internal network access still needs protection appropriate to the environment.
The Dockerfile uses npm ci. Confirm a lockfile is tracked and available in the build context; a reproducible command cannot work without its required input. Do not share a .next directory between simultaneous dev and production build processes.
## Q110. How do you investigate an incident?
Record a request ID, route, timestamp and failure stage without recording passwords or OTPs. Determine whether the client received an acknowledgement and whether the durable event exists. Inspect authoritative state before retrying an operation that might debit tokens. Restore availability, then reconcile data and document the root cause.
## Proposed service objectives
Start with explicit targets such as a measured p95 API latency under an agreed load and a maximum pending-sync age. These are future targets to define with the product, not achieved FitVibe guarantees. Keep real-time tracking latency and backend persistence latency separate in dashboards.

# 34 | Testing strategy and evidence
@part RELIABILITY AND SCALE
@refs tests/exercise-counter.test.ts; tests/rewards.test.ts; tests/challenges.test.ts; tests/validation.test.ts; package.json
## What was verified for this guide
The existing suite ran successfully: **33 tests in four files**. It covers geometry and rep transitions, reward arithmetic and percentile, challenge requirements, and validation helpers. These are valuable unit tests. They do not establish real-camera accuracy, authentication security, transaction correctness or production scalability.
## Q111. What tests would you add first?
**Database integration:** Submit one workout and assert exactly one event plus correct points and token increments. Replay the same ID, then reuse it with a changed payload. Simulate failure after insertion. Test concurrent daily-cap reservations and concurrent redemptions. These tests expose issues that a pure formula test cannot.
**Authentication integration:** Missing and expired session, protected API ownership, OTP expiry, repeated consumption, concurrent wrong guesses, and password-change session policy. Use a test database and isolated identities.
**Browser tests:** Camera permission denied, slow model load, stopping while loading, rapid Start/Stop, route navigation during inference, keyboard form use and pending-save visibility.
## Q112. How do you test exercise accuracy?
Build consented labeled sequences across people, camera positions, clothing, lighting and device classes. Label complete reps, partial reps, occlusions and transitions. Replay landmarks deterministically for logic tests, then evaluate the full camera-to-model pipeline separately. Synthetic angles cannot reveal all model and camera errors.
## Useful metrics
Rep count absolute error per set; false acceptance rate for invalid or partial attempts; false rejection rate for valid attempts; feedback delay; fraction of time tracking is unavailable; and error breakdown by supported view and device. State the evaluation set and denominator with each percentage.
## Q113. What is data leakage?
If frames from the same person and recording appear in both training and test sets, the reported result may look better than performance on a new person. Split by person/session and hold out camera conditions. Even rule tuning can overfit a small test set.
## Boundary cases worth practicing
Exactly-at-threshold angles; duration just under/at/over bounds; alternating reliable sides; degenerate points; long confidence loss; partial movement followed by exercise change; duplicated requests; and browser reload before save. A useful test attacks an invariant, not merely repeats the implementation line by line.

# 35 | Failure scenarios: walk them through
@part INTERVIEW PRACTICE
## Scenario A: The camera works, but no reps count
Check selected exercise, model readiness, landmark visibility and confidence before changing thresholds. Verify the start pose was established, both sides crossed the middle, the user returned, and range/duration passed. The visible skeleton threshold is lower than the counting threshold. Do not assume that a dot drawn on screen means a usable joint measurement.
## Scenario B: Reps appear, but tokens do not increase
Trace submission timing and HTTP status. Inspect the workout record, then the user balance field. The current token/tokens mismatch is a direct suspect. Also check whether the debounce fired and whether the user overview refetched; stale UI and failed persistence are different failures.
## Scenario C: A purchase timed out
Do not blindly retry with a new request identity. The current flow may have debited the balance before failing to create or return a purchase. Inspect both records. The improved flow needs an idempotent transaction result and reconciliation tooling.
## Scenario D: The leaderboard looks outdated
Check whether the response came from the 60-second cache, whether invalidation succeeded, whether the browser refetched and whether tie policy differs from personal rank. Do not use cached leaderboard data to decide whether a user can afford a purchase.
## Scenario E: A signed-in user is redirected to login
Check canonical URL, request protocol, secure/plain cookie naming, consistent NEXTAUTH_SECRET and session expiry. Inspect cookie metadata rather than logging token contents. Middleware and NextAuth must agree about cookie behavior behind the deployment proxy.
## Scenario F: CSS and chunks return 404
Check whether the HTML references assets from an older build or two processes are rewriting the same build directory. Stop the conflicting process, clean or move only generated output, restart one server and reload. Do not delete source files or treat every missing chunk as an authentication bug.
## Scenario G: Redis fails during redemption
The current limiter falls back to local memory rather than rejecting all purchases. Decide whether that degraded protection is acceptable for the reward value. Cache availability and spend correctness must be analyzed independently.
## Q114. How do you answer debugging questions well?
Name the symptom, list the shortest discriminating checks, find the failing boundary, explain the cause and describe a regression test. Avoid responding with a list of unrelated tools or immediately rewriting the whole architecture.

# 36 | Prioritized improvement roadmap
@part SYSTEM DESIGN
## First: correctness before new features
**P0 - reward consistency.** Correct the token field mismatch. Make workout insertion, allowance reservation and balance changes atomic. Add stable request identity and integration tests. Make redemption debit plus purchase creation transactional and idempotent. Configure a transaction-capable MongoDB deployment first.
**P0 - truthful UI.** Label calorie values as estimates, remove unenforced timing claims or implement deadlines, and make leaderboard pagination/rank semantics match the UI. Surface whether workout progress is saved or pending.
## Next: reliability and trust
**P1 - submission lifecycle.** Persist batches locally, bound flush latency, handle retries and reconcile on reconnect. Do not promise unload delivery as a guarantee.
**P1 - security.** Add credential-login abuse controls, explicit custom-route CSRF/origin review, session revocation policy and atomic OTP attempt handling. Review proxy-header trust and production-only settings.
**P1 - tracking quality.** Add view-specific setup, tracking-loss reset, confidence gating, stable-side selection where appropriate, dwell and calibration. Evaluate against labeled sequences before changing public competitive rules.
## Then: scale what is measured
**P2 - query and cache cost.** Add measured indexes, avoid repeated challenge scans, use shared connection promises and a sensible Redis outage policy. Introduce an outbox for email and reconciliation.
**P2 - product depth.** Add seasonal leaderboards, explicit accessibility modes, a duration-based calorie estimator and clear reward fulfillment states. Establish versioned scoring and historical interpretation.
## Q115. What would you do with only one week?
Choose a bounded vertical improvement: fix reward accounting and retry identity, add database integration tests, and show saved/pending feedback. Do not promise to rebuild ML, auth and deployment in the same week. A reliable narrow change is easier to demonstrate and defend.
## Q116. What would you deliberately postpone?
Microservices, a new custom-trained model, a full event-streaming platform, multi-region writes and video-based verification. They can become justified, but none is a substitute for correct updates, clear state transitions and tested failure recovery.
> These priorities are recommendations based on the inspected source. They are not a statement that the changes already exist or have been deployed.

# 37 | Improved end-to-end design proposal
@part SYSTEM DESIGN
@diagram durable
## Proposed workout session
Create a server-issued session with user ID, exercise/rule version, start time, expiry and policy limits. The browser keeps raw camera processing local and records bounded rep batches in a durable outbox. A batch contains a stable ID, sequence, rep count, duration summary and version identifiers. Treat those observations as untrusted claims even after adding a session protocol.
## Proposed ingestion transaction
Authenticate and validate -> look up duplicate batch -> validate sequence and server-time limits -> reserve daily allowance -> insert workout event -> insert reward ledger credit -> update materialized balance -> insert outbox events -> commit. Return the stored result for repeated IDs. Reject the same ID with a different payload rather than silently accepting it.
## Proposed derived processing
A worker consumes outbox events and updates challenge progress, leaderboard projections and notifications. Each handler records a unique event/handler identity so replay is harmless. Reconciliation scans for undelivered outbox records and compares ledger totals with balances. The ledger is durable; the Redis projection can be rebuilt.
## Q117. Does an outbox guarantee exactly-once processing?
No. It makes the intent to publish durable with the business transaction, but delivery can repeat. Consumers still need idempotency. The business effect can be made effectively once for a stable event identity, while transport remains at least once. Use precise language rather than claiming a distributed system never duplicates a message.
## Proposed read path
Read a current balance from authoritative materialized account state, a paginated leaderboard from a versioned projection, and workout history from indexed durable records. Expose last-updated time where staleness matters. After a successful workout, refresh or update relevant client queries rather than relying on a JWT's old points snapshot.
## Q118. What stays synchronous?
Authentication, input validation, authoritative allowance/balance checks and the durable commit stay in the acceptance path. SMTP and nonessential analytics move out. Challenge completion may be asynchronous if the UI clearly shows pending reward evaluation and the product accepts that delay.
**Design principle:** Preserve local feedback while making every accepted business effect durable and recoverable.

# 38 | A worked request walkthrough
@part CODE STUDY
@refs hooks/useExerciseCounter.ts; app/api/user/update/route.ts; lib/challenge-progress.ts; app/api/getTopUsers/route.ts
## One complete squat, then one batch
Assume the evaluator observes valid knee angles of 170 degrees, then 70 degrees, then 170 degrees, with enough elapsed time. It first establishes ready, reaches middle on the bent frame, and emits squat when the return satisfies duration and range. registerRep increases local state and shows feedback. Repeated standing frames do not increment again.
Assume ten squats accumulate and the debounce eventually fires. The hook computes a delta of ten and sends exercise Squat, reps 10 and a generated clientWorkoutId. This is a batch of ten counted cycles, not ten raw camera frames.
## Server behavior, step by step
The route loads the user from the session. It checks the rate limiter, validates the exercise and integer count, and sums workout reps since UTC midnight. If within the daily bound, it calculates 50 calorie units, 10 points and 100 tokens under the current formula. It inserts the workout record with those values.
It then updates account totals. Here the existing tokens/plural mismatch means the intended spendable token balance must not be assumed to increase correctly. Challenge evaluation independently checks all required exercise totals. Ten squats alone do not finish a challenge that requires every exercise. Finally, leaderboard cache invalidation is attempted.
## What the frontend knows
A successful response causes lastSubmittedRef to advance. The hook does not currently expose a durable saved receipt to the user or guarantee immediate refetch of all dashboard totals. A local count, a server-accepted event and a refreshed visible balance are three separate states.
## Q119. Where could this flow fail?
Camera permission; model load; low-confidence landmarks; threshold/range rejection; navigation before debounce; network request; authentication expiry; Redis wait; database connection; daily limit; duplicate insert; aggregate update; challenge evaluation; cache invalidation; or a lost response after commit. Not every failure should erase a valid local rep, and not every retry should create a new event.
## Exercise for your interview
Explain this flow in 90 seconds. Then answer: "What if the response disappears after the workout insert?" and "What if two tabs submit at the same time?" Those follow-ups test your understanding more than reciting library names.

# 39 | Mock interview: design and tradeoffs
@part INTERVIEW PRACTICE
## Q120. Why should I believe this is more than CRUD?
It includes a real-time camera pipeline, confidence-aware geometric interpretation, temporal state transitions and lifecycle cleanup. It also connects client observations to persistent, rate-limited business operations. The difficult part is managing uncertainty and consistency across those boundaries, not merely displaying database rows.
## Q121. Why not let the model decide everything?
The model supplies landmarks; business rules define what counts and how rewards work. Keeping the counting policy explicit makes it explainable and testable. A model that directly classifies repetitions would still need confidence handling, temporal evaluation, versioning and server trust controls.
## Q122. What tradeoff are you least satisfied with?
The current rules are easy to explain but too dependent on a supported camera view and bilateral visibility. I would improve calibration and exercise-specific features before adding more exercise names. I would evaluate false rejection as seriously as false acceptance.
## Q123. What would you change if tokens represented money?
I would treat the wallet as an accounting system: immutable ledger entries, transactional debits/credits, idempotency keys, reconciliation, fraud review and auditable fulfillment. I would not launch meaningful-value redemption relying on the current client count and separate writes.
## Q124. How do you know your design is better?
Define a target before changing it: fewer valid reps rejected, faster model-ready time, no balance mismatch under fault injection, or bounded pending-save age. Compare on the same test set or workload. Cleaner code and more services do not by themselves demonstrate better outcomes.
## Q125. What is your most important lesson from this project?
A feature can look correct in the browser while being wrong across retries and failures. For example, a correct reward formula does not prevent a field-name mismatch, and a unique workout index does not help if retries generate new IDs. I learned to test the full boundary where a user action becomes a durable business effect.
## Q126. What if the interviewer challenges the original technology choice?
Do not defend it as the only possible choice. Explain the original requirement and tradeoff, accept the alternative's strengths, and identify the migration trigger. For example, SQL is a strong option for a transaction-heavy rewards platform; MongoDB is not inherently superior simply because the frontend is JavaScript.

# 40 | Rapid-fire answers and common traps
@part INTERVIEW PRACTICE
| Question | Precise answer |
| Is TensorFlow.js the model? | No. It executes ML; MoveNet is the selected model. |
| Is pose estimation exercise recognition? | No. The user selects an exercise and rules interpret its motion. |
| Is a rep one frame? | No. It is a qualifying sequence with a return phase. |
| Does confidence measure good form? | No. It concerns the predicted landmark. |
| Does 2D angle remove perspective? | No. Uniform scale is different from camera rotation. |
| Is the session balance authoritative? | No. Read current database state for spending. |
| Are cookies always insecure? | No. Security depends on flags, deployment and surrounding defenses. |
| Does HttpOnly prevent all XSS impact? | No. Injected scripts can still act through the page. |
| Is Redis the wallet database? | No. It is cache/rate-limit infrastructure here. |
| Does atomic debit make purchase atomic? | No. The purchase record is a separate operation. |
| Does a UUID prevent cheating? | No. It supports identity and retries, not truth. |
| Does passing 33 tests prove accuracy? | No. They are unit tests, not a camera benchmark. |
| Are challenge deadlines enforced? | Not in the inspected evaluator. |
| Are calories personalized now? | No. They are currently reps multiplied by five. |
| Is a 30-day session instantly revocable? | Not without a revocation strategy or additional checks. |
| Is a skeleton faster computation? | No. It gives feedback while work remains pending. |
## Claims to avoid
"Every request is secure because middleware runs." "MongoDB has no transactions." "The model detects muscle activation." "We use WebGPU because the package is installed." "The app is real-time at 30 FPS." "The leaderboard is impossible to cheat." "Calories are exact." "The reward flow is exactly once." Each claim goes beyond the inspected evidence.

# 41 | Seven-day study plan with code tasks
@part STUDY WORKBOOK
## Day 1: Product and boundaries
Read chapters 1-6. Draw the architecture with no notes. Explain browser state, session state, cache state and durable database state. Open one API route and show where the user identity comes from. Deliverable: a 30-second pitch and a two-minute architecture explanation.
## Day 2: Geometry and repetitions
Read chapters 7-12 with lib/pose.ts and lib/exercise-counter.ts open. Calculate a right angle by hand. Trace a valid curl and a shallow curl through each state. Explain the exact rule that generated the message. Deliverable: a small table of frame/time/angle/state/count.
## Day 3: User variation and better tracking
Read chapters 13-16. Design a calibration screen and a tracking-loss policy. Compare single-side and bilateral rules. Explain what a custom pose score means and does not mean. Deliverable: a proposed exercise configuration with model/rule/calibration versions.
## Day 4: Rewards, calories and persistence
Read chapters 17-24. Trace a workout into MongoDB and compare token versus tokens. Explain stable idempotency keys and why a transaction is needed. Work through the MET example with different durations. Deliverable: a proposed ingestion transaction and a failed-write recovery test.
## Day 5: Authentication and security
Read chapters 25-29. Draw credential login and the next protected API request. Explain HttpOnly, Secure, SameSite, CSRF, authorization and revocation. Trace OTP issue/consume. Deliverable: a threat table with one control and one remaining gap per threat.
## Day 6: Reliability and scaling
Read chapters 30-37. Diagnose Redis failure and stale leaderboard behavior. Estimate requests per second from users and batch intervals. Define useful metrics. Deliverable: a prioritized improvement plan with three measurable success criteria.
## Day 7: Mock interview
Practice chapters 38-40 aloud. Record a 20-minute mock interview. For each answer, check: did you describe current behavior, mention a tradeoff, and avoid unsupported claims? Revisit the source for every uncertain statement.
## Coding drills, after understanding
Add integration tests for persisted reward totals; make pending batch IDs stable; add a tracking-loss transition; add per-side range tests; define a purchase request identity; and implement calorie estimates as a separate versioned module. These are practice tasks, not changes made by generating this guide.

# 42 | Whiteboard and coding exercises
@part STUDY WORKBOOK
## Exercise 1: Trace a counter
Use a bicep curl sequence: 165 degrees at 0 ms, 100 at 200 ms, 30 at 600 ms, 165 at 1400 ms. The first frame establishes ready. The second starts moving and the timer. The third reaches middle. The return has 1200 ms elapsed since movement began and 135 degrees observed range, so it counts once. Explain why another 165-degree frame does not count.
## Exercise 2: Design a duplicate test
Send the same user/clientWorkoutId/exercise/reps twice. Expect one durable event and one reward effect. Then inject failure between the event insert and total update. The current implementation exposes an inconsistency; the proposed transaction should leave either both effects or neither. Finally, reuse the same ID with a different count and require an explicit conflict.
## Exercise 3: Design a concurrent purchase test
Give an isolated test user 100 tokens and a product costing 80. Launch two requests simultaneously. A correct conditional debit permits at most one successful purchase. Verify that there is a matching receipt for the debit. Repeat with a simulated failure while creating the receipt. This is how you separate balance safety from workflow atomicity.
## Exercise 4: Design a calibration policy
Define what constitutes a usable camera view, the minimum confidence, the number of stable frames, the maximum allowed confidence gap and when side selection may change. Explain how the policy differs between personal progress and a competitive challenge. Do not invent universally safe physical range targets.
## Exercise 5: Explain a cache race
Reader misses cache and reads old score. Writer commits new score and invalidates. Reader writes old result into cache. Show why invalidation alone is not perfect freshness. Then propose version checks or accept bounded staleness with a clearly stated TTL.
## Exercise 6: Budget a system
Assume 2,000 simultaneous trackers, one batch per 20 seconds, average payload 1 KB. That implies about 100 requests/sec and 100 KB/sec of request bodies, excluding HTTP/TLS overhead. If each request does four database operations, start planning for about 400 operations/sec, then test burst behavior. These are exercise assumptions, not production facts.
## Scoring your answers
Award one point each for correct behavior, identified failure, sensible mitigation, explicit tradeoff and a verification plan. A complete answer needs all five, even if the code sample is short.

# 43 | Glossary in simple language
@part REFERENCE
| Term | Meaning in FitVibe |
| Inference | Running a pretrained model on a frame to obtain predictions. |
| Landmark / keypoint | An estimated body-joint location plus confidence. |
| Tensor | A numerical array used by the ML runtime. |
| Backend, in TFJS | The execution engine for tensor operations, not the HTTP server. |
| State machine | Rules describing which movement phase can follow another. |
| Hysteresis | Separate boundaries that reduce rapid switching caused by noise. |
| Calibration | Measuring an initial setup to adapt a later interpretation. |
| Confidence gate | Refusing to judge a frame when observations are unreliable. |
| Debounce | Waiting until repeated changes settle before acting. |
| Throttle | Limiting how often an action runs during continuing changes. |
| Idempotency | Repeating one logical operation without repeating its effect. |
| Atomicity | A defined group of changes succeeds together or not at all. |
| Ledger | Durable records of credits, debits and reversals. |
| Projection | A derived view, such as a cached score or account total. |
| Outbox | Events stored with a business change for later reliable dispatch. |
| Reconciliation | Comparing derived values with source records and repairing drift. |
| Authentication | Establishing who is making a request. |
| Authorization | Deciding what that identity may do. |
| JWT | A token format; FitVibe uses NextAuth's managed JWT-session flow. |
| CSRF | Tricking a browser into sending an unwanted authenticated request. |
| XSS | Untrusted script executing in a trusted page context. |
| TTL | Time-to-live used for expiry or eventual cleanup. |
| p95 latency | A duration at or below which 95% of measured requests finish. |
| MET | A conventional relative activity-intensity measure for estimation. |
| Gross / net calories | Estimate including resting energy / activity above that reference. |
| Trust boundary | A point where input must not be assumed correct or authorized. |

# 44 | Source map and verification notes
@part REFERENCE
## Repository evidence
The source map on the following pages lists the important files and symbol locations reviewed for this guide. Use an editor's symbol search if later edits shift line numbers. The project source is the authority for CURRENT statements; proposed snippets are intentionally marked and are not copied implementations.
The existing unit suite was executed during preparation: four files, 33 passing tests. No live accounts were registered, no reward purchases were made, no private camera session was captured, and no production load test was run. Source inspection establishes intended code paths, not proof of successful deployment behavior.
## What the sample guide contributed
The supplied StoreHUBX guide provided the organizational pattern: a short pitch, stack rationale, architecture, data model, defensible decisions and interview Q&A. StoreHUBX's workers, GitHub builds, storage and metrics stack were not copied as facts about FitVibe. This guide expands that pattern around the actual FitVibe repository and the topics raised in your earlier questions.
## External technical references
[S1] TensorFlow: MoveNet tutorial. Model purpose, keypoints and Lightning/Thunder distinction.
https://www.tensorflow.org/hub/tutorials/movenet
[S2] Google AI Edge: Pose Landmarker guide. Alternative landmark model and output capabilities.
https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker
[S3] 2024 Compendium of Physical Activities and Adult Compendium. Activity-intensity definitions and categories; consult the appropriate population and activity description. The guide's numerical example is illustrative.
https://pacompendium.com/
https://pacompendium.com/adult-compendium/
[S4] MongoDB: Atomicity and Transactions. Single-document updates versus multi-document transaction boundaries.
https://www.mongodb.com/docs/manual/core/write-operations-atomicity/
[S5] NextAuth.js v4: Options. Session strategy, cookie configuration and secret behavior.
https://next-auth.js.org/configuration/options
[S6] NextAuth.js v4: REST API. Authentication endpoint behavior and CSRF handling.
https://next-auth.js.org/getting-started/rest-api
## Final preparation rule
When an interviewer asks "Why did you use this?", begin with the requirement. When they ask "Does it work?", begin with evidence. When they ask "What would you improve?", begin with the most consequential failure boundary.
