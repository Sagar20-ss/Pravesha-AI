# Pravesha AI Database System
$global:DataPath = "data"
$global:StudentsFile = "$DataPath\students.json"
$global:DriversFile = "$DataPath\drivers.json"
$global:BusesFile = "$DataPath\buses.json"
$global:AttendanceFile = "$DataPath\attendance.json"

# Create data directory
if (!(Test-Path $DataPath)) { New-Item -ItemType Directory -Path $DataPath -Force }

# Initialize database
function Initialize-Database {
    # Students
    if (!(Test-Path $StudentsFile)) {
        $students = @(
            @{
                id = "STU001"
                usn = "1RV20CS001"
                name = "Rohan Sharma"
                branch = "B.Tech"
                year = "3rd Year"
                bus = "KA01AB1234"
                phone = "9876543210"
                parentPhone = "9876543211"
                address = "Bangalore"
                photo = "student_001.jpg"
                registered = "2024-01-15"
                status = "Active"
            },
            @{
                id = "STU002"
                usn = "1RV20CS002"
                name = "Priya Patel"
                branch = "BCA"
                year = "2nd Year"
                bus = "KA01CD5678"
                phone = "9876543212"
                parentPhone = "9876543213"
                address = "Bangalore"
                photo = "student_002.jpg"
                registered = "2024-01-16"
                status = "Active"
            }
        )
        $students | ConvertTo-Json | Out-File $StudentsFile
    }
    
    # Drivers
    if (!(Test-Path $DriversFile)) {
        $drivers = @(
            @{
                id = "DRV001"
                name = "Rajesh Kumar"
                license = "DL12345678901234"
                phone = "9876543201"
                address = "Bangalore"
                experience = "8 years"
                bus = "KA01AB1234"
                username = "driver01"
                password = "driver123"
                photo = "driver_001.jpg"
                emergency = "9876543202"
                joined = "2023-06-15"
                status = "Active"
            },
            @{
                id = "DRV002"
                name = "Suresh Patel"
                license = "DL98765432109876"
                phone = "9876543203"
                address = "Bangalore"
                experience = "5 years"
                bus = "KA01CD5678"
                username = "driver02"
                password = "driver123"
                photo = "driver_002.jpg"
                emergency = "9876543204"
                joined = "2023-08-20"
                status = "Active"
            }
        )
        $drivers | ConvertTo-Json | Out-File $DriversFile
    }
    
    # Buses
    if (!(Test-Path $BusesFile)) {
        $buses = @(
            @{
                number = "KA01AB1234"
                route = "Marathahalli to RV College"
                capacity = 40
                driver = "Rajesh Kumar"
                driverId = "DRV001"
                students = @("1RV20CS001", "1RV20CS003", "1RV20CS005")
                status = "Active"
                insurance = "2024-12-31"
                lastService = "2024-01-10"
            },
            @{
                number = "KA01CD5678"
                route = "Koramangala to RV College"
                capacity = 35
                driver = "Suresh Patel"
                driverId = "DRV002"
                students = @("1RV20CS002", "1RV20CS004", "1RV20CS006")
                status = "Active"
                insurance = "2024-11-30"
                lastService = "2024-01-05"
            }
        )
        $buses | ConvertTo-Json | Out-File $BusesFile
    }
    
    # Attendance
    if (!(Test-Path $AttendanceFile)) {
        $attendance = @(
            @{
                date = (Get-Date -Format "yyyy-MM-dd")
                usn = "1RV20CS001"
                name = "Rohan Sharma"
                bus = "KA01AB1234"
                boarding = "08:15 AM"
                departure = "04:30 PM"
                status = "Present"
            },
            @{
                date = (Get-Date -Format "yyyy-MM-dd")
                usn = "1RV20CS002"
                name = "Priya Patel"
                bus = "KA01CD5678"
                boarding = "08:20 AM"
                departure = "04:25 PM"
                status = "Present"
            }
        )
        $attendance | ConvertTo-Json | Out-File $AttendanceFile
    }
    
    Write-Host "Database initialized!" -ForegroundColor Green
}

# Add student
function Add-Student {
    param($usn, $name, $branch, $year, $bus, $phone, $parentPhone, $address)
    
    $students = Get-Content $StudentsFile | ConvertFrom-Json
    $newId = "STU{0:D3}" -f ($students.Count + 1)
    
    $student = @{
        id = $newId
        usn = $usn
        name = $name
        branch = $branch
        year = $year
        bus = $bus
        phone = $phone
        parentPhone = $parentPhone
        address = $address
        photo = "student_$newId.jpg"
        registered = (Get-Date -Format "yyyy-MM-dd")
        status = "Active"
    }
    
    $students += $student
    $students | ConvertTo-Json | Out-File $StudentsFile
    return $student
}

# Add driver
function Add-Driver {
    param($name, $license, $phone, $address, $experience, $bus, $emergency)
    
    $drivers = Get-Content $DriversFile | ConvertFrom-Json
    $newId = "DRV{0:D3}" -f ($drivers.Count + 1)
    $username = "driver{0:D2}" -f ($drivers.Count + 1)
    
    $driver = @{
        id = $newId
        name = $name
        license = $license
        phone = $phone
        address = $address
        experience = $experience
        bus = $bus
        username = $username
        password = "driver123"
        photo = "driver_$newId.jpg"
        emergency = $emergency
        joined = (Get-Date -Format "yyyy-MM-dd")
        status = "Active"
    }
    
    $drivers += $driver
    $drivers | ConvertTo-Json | Out-File $DriversFile
    return $driver
}

# Get all students
function Get-Students {
    if (Test-Path $StudentsFile) {
        return Get-Content $StudentsFile | ConvertFrom-Json
    }
    return @()
}

# Get all drivers
function Get-Drivers {
    if (Test-Path $DriversFile) {
        return Get-Content $DriversFile | ConvertFrom-Json
    }
    return @()
}

# Mark attendance
function Mark-Attendance {
    param($usn, $bus, $type)
    
    $students = Get-Students
    $student = $students | Where-Object { $_.usn -eq $usn }
    
    if (!$student) { return $null }
    
    $attendance = if (Test-Path $AttendanceFile) {
        Get-Content $AttendanceFile | ConvertFrom-Json
    } else { @() }
    
    $today = Get-Date -Format "yyyy-MM-dd"
    $time = Get-Date -Format "hh:mm tt"
    
    $entry = $attendance | Where-Object { $_.date -eq $today -and $_.usn -eq $usn }
    
    if ($entry) {
        if ($type -eq "departure") {
            $entry.departure = $time
        }
    } else {
        $newEntry = @{
            date = $today
            usn = $usn
            name = $student.name
            bus = $bus
            boarding = if ($type -eq "boarding") { $time } else { "" }
            departure = if ($type -eq "departure") { $time } else { "" }
            status = "Present"
        }
        $attendance += $newEntry
    }
    
    $attendance | ConvertTo-Json | Out-File $AttendanceFile
    return $student.name
}

# Start database
Initialize-Database
Write-Host "Pravesha AI Database Ready!" -ForegroundColor Cyan
