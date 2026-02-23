###############################################################################
#  FastAPI Backend - PowerShell Test Specification
#  Run: .\test_api.ps1        (make sure the server is running first)
#  Server: uvicorn app.main:app --reload
###############################################################################

$BASE = "http://127.0.0.1:8000"
$API  = "$BASE/api"

# ---- Helper: pretty-print results ----
function Show-Result {
    param([string]$TestName, $Response)
    Write-Host ""
    Write-Host "============================================" -ForegroundColor Cyan
    Write-Host " TEST: $TestName" -ForegroundColor Yellow
    Write-Host "============================================" -ForegroundColor Cyan
    Write-Host "Status: $($Response.StatusCode)" -ForegroundColor Green
    # Try to format JSON, fallback to raw content
    try {
        $Response.Content | ConvertFrom-Json | ConvertTo-Json -Depth 5
    } catch {
        $Response.Content
    }
}

# Store token globally for authenticated requests
$script:TOKEN = ""

function Get-AuthHeaders {
    return @{
        "Authorization" = "Bearer $script:TOKEN"
        "Content-Type"  = "application/json"
    }
}

###############################################################################
# 1. HEALTH & ROOT
###############################################################################

Write-Host "`n############################" -ForegroundColor Magenta
Write-Host " SECTION 1: HEALTH & ROOT"   -ForegroundColor Magenta
Write-Host "############################" -ForegroundColor Magenta

# 1.1 Root endpoint
$r = Invoke-WebRequest -Uri "$API/" -Method GET -SkipHttpErrorCheck
Show-Result "GET /api/ (Root)" $r

# 1.2 Health check
$r = Invoke-WebRequest -Uri "$API/health" -Method GET -SkipHttpErrorCheck
Show-Result "GET /api/health" $r

###############################################################################
# 2. USERS - CREATE
###############################################################################

Write-Host "`n############################" -ForegroundColor Magenta
Write-Host " SECTION 2: CREATE USERS"    -ForegroundColor Magenta
Write-Host "############################" -ForegroundColor Magenta

# 2.1 Create User A (Instructor)
$userA = @{
    email    = "instructor@test.com"
    password = "password123"
    name     = "Test Instructor"
    rol      = "instructor"
} | ConvertTo-Json

$r = Invoke-WebRequest -Uri "$API/users/" -Method POST -Body $userA -ContentType "application/json" -SkipHttpErrorCheck
Show-Result "POST /api/users/ (Create Instructor)" $r
$userAId = ($r.Content | ConvertFrom-Json).id

# 2.2 Create User B (Student)
$userB = @{
    email    = "student@test.com"
    password = "password456"
    name     = "Test Student"
    rol      = "student"
} | ConvertTo-Json

$r = Invoke-WebRequest -Uri "$API/users/" -Method POST -Body $userB -ContentType "application/json" -SkipHttpErrorCheck
Show-Result "POST /api/users/ (Create Student)" $r
$userBId = ($r.Content | ConvertFrom-Json).id

# 2.3 Try creating duplicate email (expect 400)
$r = Invoke-WebRequest -Uri "$API/users/" -Method POST -Body $userA -ContentType "application/json" -SkipHttpErrorCheck
Show-Result "POST /api/users/ (Duplicate Email - expect 400)" $r

###############################################################################
# 3. USERS - READ
###############################################################################

Write-Host "`n############################" -ForegroundColor Magenta
Write-Host " SECTION 3: READ USERS"      -ForegroundColor Magenta
Write-Host "############################" -ForegroundColor Magenta

# 3.1 Get all users (no auth required)
$r = Invoke-WebRequest -Uri "$API/users/" -Method GET -SkipHttpErrorCheck
Show-Result "GET /api/users/ (List All)" $r

# 3.2 Get all users with pagination
$r = Invoke-WebRequest -Uri "$API/users/?skip=0&limit=1" -Method GET -SkipHttpErrorCheck
Show-Result "GET /api/users/?skip=0&limit=1 (Pagination)" $r

###############################################################################
# 4. USERS - LOGIN
###############################################################################

Write-Host "############################" -ForegroundColor Magenta
Write-Host " SECTION 4: LOGIN"           -ForegroundColor Magenta
Write-Host "############################" -ForegroundColor Magenta

# 4.1 Login as Instructor (User A) - OAuth2 uses form data with "username" field
$loginBody = "username=instructor@test.com&password=password123"
$r = Invoke-WebRequest -Uri "$API/users/login" -Method POST -Body $loginBody -ContentType "application/x-www-form-urlencoded" -SkipHttpErrorCheck
Show-Result "POST /api/users/login (Instructor Login)" $r
$script:TOKEN = ($r.Content | ConvertFrom-Json).access_token

Write-Host "`n>>> Token saved for authenticated requests <<<" -ForegroundColor Green

# 4.2 Login with wrong password (expect 401)
$badLogin = "username=instructor@test.com&password=wrongpassword"
$r = Invoke-WebRequest -Uri "$API/users/login" -Method POST -Body $badLogin -ContentType "application/x-www-form-urlencoded" -SkipHttpErrorCheck
Show-Result "POST /api/users/login (Wrong Password - expect 401)" $r

# 4.3 Login with non-existent user (expect 401)
$noUser = "username=nobody@test.com&password=anything"
$r = Invoke-WebRequest -Uri "$API/users/login" -Method POST -Body $noUser -ContentType "application/x-www-form-urlencoded" -SkipHttpErrorCheck
Show-Result "POST /api/users/login (Non-existent User - expect 401)" $r

###############################################################################
# 5. USERS - GET /me (Authenticated)
###############################################################################

Write-Host "`n############################" -ForegroundColor Magenta
Write-Host " SECTION 5: GET /me"         -ForegroundColor Magenta
Write-Host "############################" -ForegroundColor Magenta

# 5.1 Get current user profile gere calls the function that calls (Get-AuthHeaders) function to have the value of the token      
$r = Invoke-WebRequest -Uri "$API/users/me" -Method GET -Headers (Get-AuthHeaders) -SkipHttpErrorCheck
Show-Result "GET /api/users/me (Authenticated)" $r

# 5.2 Get /me without token (expect 401)
$r = Invoke-WebRequest -Uri "$API/users/me" -Method GET -SkipHttpErrorCheck
Show-Result "GET /api/users/me (No Token - expect 401)" $r

###############################################################################
# 6. USERS - UPDATE
###############################################################################

Write-Host "`n############################" -ForegroundColor Magenta
Write-Host " SECTION 6: UPDATE USERS"    -ForegroundColor Magenta
Write-Host "############################" -ForegroundColor Magenta

# 6.1 Update user name (partial update)
$updateName = @{ name = "Updated Instructor Name" } | ConvertTo-Json
$r = Invoke-WebRequest -Uri "$API/users/$userAId" -Method PUT -Body $updateName -Headers (Get-AuthHeaders) -SkipHttpErrorCheck
Show-Result "PUT /api/users/$userAId (Update Name)" $r

# 6.2 Update user rol
$updateRol = @{ rol = "admin" } | ConvertTo-Json
$r = Invoke-WebRequest -Uri "$API/users/$userBId" -Method PUT -Body $updateRol -Headers (Get-AuthHeaders) -SkipHttpErrorCheck
Show-Result "PUT /api/users/$userBId (Update Rol)" $r

# 6.3 Update non-existent user (expect 404)
$updateGhost = @{ name = "Ghost" } | ConvertTo-Json
$r = Invoke-WebRequest -Uri "$API/users/99999" -Method PUT -Body $updateGhost -Headers (Get-AuthHeaders) -SkipHttpErrorCheck
Show-Result "PUT /api/users/99999 (Non-existent - expect 404)" $r

# 6.4 Update without auth (expect 401)
$r = Invoke-WebRequest -Uri "$API/users/$userAId" -Method PUT -Body $updateName -ContentType "application/json" -SkipHttpErrorCheck
Show-Result "PUT /api/users/$userAId (No Token - expect 401)" $r

###############################################################################
# 7. COURSES - CREATE (Authenticated)
###############################################################################

Write-Host "`n############################" -ForegroundColor Magenta
Write-Host " SECTION 7: CREATE COURSES"  -ForegroundColor Magenta
Write-Host "############################" -ForegroundColor Magenta

# 7.1 Create Course A (owned by Instructor)
$courseA = @{
    title       = "Python 101"
    description = "Introduction to Python programming"
} | ConvertTo-Json

$r = Invoke-WebRequest -Uri "$API/courses/" -Method POST -Body $courseA -Headers (Get-AuthHeaders) -SkipHttpErrorCheck
Show-Result "POST /api/courses/ (Create Python 101)" $r
$courseAId = ($r.Content | ConvertFrom-Json).id

# 7.2 Create Course B (owned by Instructor)
$courseB = @{
    title       = "FastAPI Advanced"
    description = "Advanced FastAPI patterns"
} | ConvertTo-Json

$r = Invoke-WebRequest -Uri "$API/courses/" -Method POST -Body $courseB -Headers (Get-AuthHeaders) -SkipHttpErrorCheck
Show-Result "POST /api/courses/ (Create FastAPI Advanced)" $r
$courseBId = ($r.Content | ConvertFrom-Json).id

# 7.3 Create course without auth (expect 401)
$r = Invoke-WebRequest -Uri "$API/courses/" -Method POST -Body $courseA -ContentType "application/json" -SkipHttpErrorCheck
Show-Result "POST /api/courses/ (No Token - expect 401)" $r

###############################################################################
# 8. COURSES - READ (Authenticated)
###############################################################################

Write-Host "`n############################" -ForegroundColor Magenta
Write-Host " SECTION 8: READ COURSES"    -ForegroundColor Magenta
Write-Host "############################" -ForegroundColor Magenta

# 8.1 Get all courses
$r = Invoke-WebRequest -Uri "$API/courses/" -Method GET -Headers (Get-AuthHeaders) -SkipHttpErrorCheck
Show-Result "GET /api/courses/ (List All)" $r

# 8.2 Get courses with pagination
$r = Invoke-WebRequest -Uri "$API/courses/?skip=0&limit=1" -Method GET -Headers (Get-AuthHeaders) -SkipHttpErrorCheck
Show-Result "GET /api/courses/?skip=0&limit=1 (Pagination)" $r

# 8.3 Get courses without auth (expect 401)
$r = Invoke-WebRequest -Uri "$API/courses/" -Method GET -SkipHttpErrorCheck
Show-Result "GET /api/courses/ (No Token - expect 401)" $r

###############################################################################
# 9. COURSES - UPDATE (Authenticated + Ownership)
###############################################################################

Write-Host "`n############################"   -ForegroundColor Magenta
Write-Host " SECTION 9: UPDATE COURSES"      -ForegroundColor Magenta
Write-Host "############################"     -ForegroundColor Magenta

# 9.1 Update course title (partial update, as owner)
$updateTitle = @{ title = "Python 101 - Updated" } | ConvertTo-Json
$r = Invoke-WebRequest -Uri "$API/courses/$courseAId" -Method PUT -Body $updateTitle -Headers (Get-AuthHeaders) -SkipHttpErrorCheck
Show-Result "PUT /api/courses/$courseAId (Update Title - Owner)" $r

# 9.2 Update course description
$updateDesc = @{ description = "Updated description for FastAPI" } | ConvertTo-Json
$r = Invoke-WebRequest -Uri "$API/courses/$courseBId" -Method PUT -Body $updateDesc -Headers (Get-AuthHeaders) -SkipHttpErrorCheck
Show-Result "PUT /api/courses/$courseBId (Update Description - Owner)" $r

# 9.3 Update non-existent course (expect 404)
$r = Invoke-WebRequest -Uri "$API/courses/99999" -Method PUT -Body $updateTitle -Headers (Get-AuthHeaders) -SkipHttpErrorCheck
Show-Result "PUT /api/courses/99999 (Non-existent - expect 404)" $r

# 9.4 Login as Student and try to update Instructor's course (expect 403)
$loginStudent = "username=student@test.com&password=password456"
$r = Invoke-WebRequest -Uri "$API/users/login" -Method POST -Body $loginStudent -ContentType "application/x-www-form-urlencoded" -SkipHttpErrorCheck
$studentToken = ($r.Content | ConvertFrom-Json).access_token

$studentHeaders = @{
    "Authorization" = "Bearer $studentToken"
    "Content-Type"  = "application/json"
}
$r = Invoke-WebRequest -Uri "$API/courses/$courseAId" -Method PUT -Body $updateTitle -Headers $studentHeaders -SkipHttpErrorCheck
Show-Result "PUT /api/courses/$courseAId (Not Owner - expect 403)" $r

###############################################################################
# 10. COURSES - DELETE (Authenticated + Ownership)
###############################################################################

Write-Host "`n#############################"  -ForegroundColor Magenta
Write-Host " SECTION 10: DELETE COURSES"     -ForegroundColor Magenta
Write-Host "#############################"    -ForegroundColor Magenta

# 10.1 Try deleting course as non-owner (expect 403)
$r = Invoke-WebRequest -Uri "$API/courses/$courseAId" -Method DELETE -Headers $studentHeaders -SkipHttpErrorCheck
Show-Result "DELETE /api/courses/$courseAId (Not Owner - expect 403)" $r

# 10.2 Delete course as owner (re-login as Instructor)
$r = Invoke-WebRequest -Uri "$API/courses/$courseBId" -Method DELETE -Headers (Get-AuthHeaders) -SkipHttpErrorCheck
Show-Result "DELETE /api/courses/$courseBId (Owner Delete)" $r

# 10.3 Delete non-existent course (expect 404)
$r = Invoke-WebRequest -Uri "$API/courses/99999" -Method DELETE -Headers (Get-AuthHeaders) -SkipHttpErrorCheck
Show-Result "DELETE /api/courses/99999 (Non-existent - expect 404)" $r

###############################################################################
# 11. USERS - DELETE
###############################################################################

Write-Host "`n#############################"  -ForegroundColor Magenta
Write-Host " SECTION 11: DELETE USERS"       -ForegroundColor Magenta
Write-Host "#############################"    -ForegroundColor Magenta

# 11.1 Delete user B (Student)
$r = Invoke-WebRequest -Uri "$API/users/$userBId" -Method DELETE -Headers (Get-AuthHeaders) -SkipHttpErrorCheck
Show-Result "DELETE /api/users/$userBId (Delete Student)" $r

# 11.2 Delete user A (Instructor) - also deletes remaining courses
$r = Invoke-WebRequest -Uri "$API/users/$userAId" -Method DELETE -Headers (Get-AuthHeaders) -SkipHttpErrorCheck
Show-Result "DELETE /api/users/$userAId (Delete Instructor)" $r

# 11.3 Delete non-existent user (expect 404)
$r = Invoke-WebRequest -Uri "$API/users/99999" -Method DELETE -Headers (Get-AuthHeaders) -SkipHttpErrorCheck
Show-Result "DELETE /api/users/99999 (Non-existent - expect 404)" $r

###############################################################################
# DONE
###############################################################################

Write-Host "`n" 
Write-Host "============================================" -ForegroundColor Green
Write-Host " ALL TESTS COMPLETED!" -ForegroundColor Green
Write-Host "============================================" -ForegroundColor Green
Write-Host ""
