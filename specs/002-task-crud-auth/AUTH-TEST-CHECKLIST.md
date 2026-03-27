# Phase 3: Authentication Flow Test Checklist

**User Story 1**: User Registration and Authentication  
**Date**: 2026-03-22  
**Status**: Ready for Manual Testing

---

## Pre-Test Setup

- [ ] Backend server running on `http://localhost:8000`
- [ ] Frontend dev server running on `http://localhost:3000`
- [ ] Environment variables configured:
  - `DATABASE_URL` set in backend/.env
  - `BETTER_AUTH_SECRET` set in both backend/.env and frontend/.env.local
  - `NEXT_PUBLIC_API_URL` set in frontend/.env.local

---

## Test 1: New User Registration (T-023)

**Objective**: Verify new users can create an account

### Steps:
1. Navigate to `http://localhost:3000/signup`
2. Enter valid email (e.g., `test@example.com`)
3. Enter password with 8+ characters
4. Click "Sign Up" button

### Expected Results:
- [ ] Form validates email format
- [ ] Form requires password (min 8 characters)
- [ ] Loading spinner appears during submission
- [ ] User is redirected to `/dashboard` on success
- [ ] Session is automatically created (logged in)
- [ ] Dashboard layout shows user email in header

### Error Cases:
- [ ] Invalid email format shows error message
- [ ] Empty required fields show validation errors
- [ ] Network error shows user-friendly message

---

## Test 2: Existing User Login (T-024)

**Objective**: Verify users can sign in with valid credentials

### Steps:
1. Navigate to `http://localhost:3000/login`
2. Enter registered email
3. Enter correct password
4. Click "Sign In" button

### Expected Results:
- [ ] Form validates email format
- [ ] Form requires password
- [ ] Loading spinner appears during submission
- [ ] User is redirected to `/dashboard` on success
- [ ] Session persists after page refresh

### Error Cases:
- [ ] Invalid email shows error: "Invalid credentials. Please try again."
- [ ] Wrong password shows error: "Invalid credentials. Please try again."
- [ ] Empty fields show validation errors
- [ ] Error alert displays in red with error icon

---

## Test 3: Session Persistence (T-027)

**Objective**: Verify session persists across page refreshes and navigation

### Steps:
1. Login successfully
2. Refresh the browser page (F5)
3. Navigate to different routes
4. Close and reopen browser tab

### Expected Results:
- [ ] Session persists after page refresh
- [ ] User remains authenticated during navigation
- [ ] Dashboard layout continues to show user email
- [ ] No unexpected logouts occur

---

## Test 4: Protected Routes (T-025)

**Objective**: Verify unauthenticated users cannot access dashboard

### Steps:
1. Logout or clear session
2. Navigate directly to `http://localhost:3000/dashboard`
3. Observe behavior

### Expected Results:
- [ ] User is redirected to `/login` page
- [ ] Loading state appears briefly during session check
- [ ] Dashboard content is not visible to unauthenticated users

---

## Test 5: User Email Display & Logout (T-026)

**Objective**: Verify user email is shown and logout works correctly

### Steps:
1. Login successfully
2. Observe header in dashboard layout
3. Click "Logout" button

### Expected Results:
- [ ] User email is displayed in header (top right)
- [ ] Logout button is visible and clickable
- [ ] Loading spinner appears during logout
- [ ] User is redirected to `/login` after logout
- [ ] Session is cleared (cannot access dashboard without re-login)

---

## Test 6: Backend JWT Verification (T-029)

**Objective**: Verify backend correctly extracts user.id from JWT token

### Steps:
1. Login as a user
2. Open browser DevTools → Network tab
3. Make an authenticated API request
4. Inspect Authorization header

### Expected Results:
- [ ] JWT token is included in `Authorization: Bearer <token>` header
- [ ] Backend `get_current_user()` dependency extracts user.id from token
- [ ] Backend `get_current_user()` dependency extracts email from token
- [ ] Invalid/expired tokens return 401 Unauthorized
- [ ] Missing tokens return 401 with "Missing authentication token"

### Manual API Test (Optional):
```bash
# Get token from browser storage or network tab
TOKEN="your_jwt_token_here"

# Test authenticated endpoint
curl -H "Authorization: Bearer $TOKEN" http://localhost:8000/api/tasks

# Expected: 200 OK (or 404 if no tasks exist)
# Not: 401 Unauthorized
```

---

## Test 7: Complete Auth Flow (T-030)

**Objective**: End-to-end authentication flow validation

### Full Flow Steps:
1. **Signup**: Create new account with `testuser@example.com`
2. **Verify**: Confirm redirected to dashboard
3. **Check Session**: Refresh page, verify still logged in
4. **Check Email Display**: Verify email shows in header
5. **Logout**: Click logout button
6. **Verify Logout**: Confirm redirected to login
7. **Protected Route**: Try accessing `/dashboard` directly
8. **Login**: Sign in with same credentials
9. **Final Check**: Verify dashboard access restored

### Expected Results:
- [ ] Signup creates account and logs in automatically
- [ ] Session persists across refreshes
- [ ] Email displays correctly in dashboard header
- [ ] Logout clears session and redirects to login
- [ ] Protected routes redirect unauthenticated users
- [ ] Login restores access to dashboard

---

## Test Summary

| Test | Status | Notes |
|------|--------|-------|
| T1: Registration | ⬜ Pass / ⬜ Fail | |
| T2: Login | ⬜ Pass / ⬜ Fail | |
| T3: Session Persistence | ⬜ Pass / ⬜ Fail | |
| T4: Protected Routes | ⬜ Pass / ⬜ Fail | |
| T5: Email Display & Logout | ⬜ Pass / ⬜ Fail | |
| T6: Backend JWT | ⬜ Pass / ⬜ Fail | |
| T7: Complete Flow | ⬜ Pass / ⬜ Fail | |

---

## Known Issues

| Issue | Severity | Description | Workaround |
|-------|----------|-------------|------------|
| None | - | No known issues at this time | - |

---

## Sign-Off

**Tester**: _______________  
**Date**: _______________  
**Phase 3 Status**: ⬜ Complete / ⬜ Blocked / ⬜ Failed

**Notes**:
