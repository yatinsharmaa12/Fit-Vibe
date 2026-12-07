# FitVibe (React + Next.js + GraphQL Edition)

## Overview

This folder contains the GraphQL version of FitVibe. All custom REST API endpoints have been replaced with a single typed GraphQL API at `/api/graphql` powered by **GraphQL Yoga**, while preserving the **React 19 / Next.js App Router** frontend, **NextAuth** authentication (`/api/auth/[...nextauth]`), **MongoDB**, **Redis**, and **TensorFlow.js (MoveNet)** pose tracking.

## GraphQL API (`/api/graphql`)

### Queries
- `health`: Service liveness check (`status`, `timestamp`)
- `me`: Current authenticated user summary (`id`, `name`, `email`, `points`, `calories`, `tokens`, `rank`, `totalUsers`, `percentile`)
- `leaderboard(limit: Int = 5)`: Cached top performers ordered by points
- `products`: Active rewards store catalog
- `myPoses`: Authenticated user's saved custom poses
- `challenges`: Challenge definitions and per-exercise progress

### Mutations
- `sendOtp(email: String!)`: Generates and emails a 6-digit registration OTP (returns `devOtp` in non-production when SMTP is not configured)
- `verifyOtp(email: String!, otp: String!)`: Verifies and consumes a 6-digit OTP
- `register(input: RegisterInput!)`: Creates a new user account after OTP verification
- `recordWorkout(input: RecordWorkoutInput!)`: Records idempotent workout reps, awards calories/points/tokens, evaluates challenges, and invalidates leaderboard cache
- `startChallenge(challengeId: String!)`: Enrolls the user in a challenge
- `purchaseProduct(productId: String!)`: Atomically deducts tokens and creates a purchase receipt
- `sendPurchaseEmail(purchaseId: ID!)`: Sends purchase confirmation email
- `updateProfile(input: UpdateProfileInput!)`: Updates user name and/or password
- `addPose(input: AddPoseInput!)`: Saves a validated 17-keypoint custom pose

## Getting Started

```bash
cd graphql-version
npm install
cp .env.example .env
npm run dev
```

Visit `http://localhost:3000`. You can also explore the GraphQL schema interactively at `http://localhost:3000/api/graphql` in development.

## Verification

```bash
npm run typecheck
npm run lint
npm test
npm run build
```
