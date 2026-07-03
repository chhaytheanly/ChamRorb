# AI Agent Implementation Guide

## Session-Based Fastener Counting System

## Overview

This document defines the implementation requirements for adding a **Session Management API** to the existing Python-based fastener counting system.

The objective is to separate the **Computer Vision Engine** from the **Business Logic** while allowing operators to create named counting sessions (e.g., *Bolt*, *Nut*, *Screw*) before counting begins.

---

# High-Level Architecture

```
                    +----------------------+
                    |   Admin Dashboard    |
                    |   (React / Next.js)  |
                    +----------+-----------+
                               |
                               | REST API
                               |
                    +----------v-----------+
                    |     NestJS API       |
                    |----------------------|
                    | Session Management   |
                    | Database             |
                    | Redis Subscriber     |
                    | WebSocket Gateway    |
                    +----------+-----------+
                               |
                      Redis Pub/Sub
                               |
                    +----------v-----------+
                    | Python Vision Engine |
                    |----------------------|
                    | RealSense Camera     |
                    | YOLO Detection       |
                    | ByteTrack            |
                    | Polygon Counter      |
                    | Event Publisher      |
                    +----------------------+
```

---

# Design Principles

## Python Responsibilities

The Python application should ONLY perform:

* Camera acquisition
* Object detection
* Object tracking
* Counting
* Publishing events

The Python application **must not**

* expose REST APIs
* manage sessions
* write directly to the database
* contain business logic
* know about users

---

## NestJS Responsibilities

NestJS owns all business logic.

Responsibilities include:

* Create counting sessions
* Stop counting sessions
* Store history
* Update total counts
* WebSocket communication
* Configuration API
* Health API
* Authentication (future)
* Dashboard API

---

# Operator Workflow

The operator must create a session before counting starts.

```
Operator

↓

Enter Product Name

↓

Bolt

↓

Click "Start Session"

↓

Session Created

↓

Python Starts Counting

↓

Dashboard Updates Live

↓

Operator Clicks Stop

↓

Session Saved
```

The operator should always know **what product is currently being counted**.

---

# Dashboard Requirements

## Before Counting

Display a form containing:

```
Product Name *

Operator (Optional)

Notes (Optional)

[ Start Session ]
```

Rules:

* Product Name is required.
* Start Session button remains disabled until Product Name is entered.
* Only one active session may exist at a time.

---

## During Counting

Display:

```
Current Session

Product
Bolt

Status
Running

Current Count
1250

FPS
41

Elapsed Time
00:12:45

[ Stop Session ]
```

The dashboard updates automatically using WebSockets.

---

## History Page

Allow searching by product name.

Example:

```
Search

Bolt

--------------------------------

Bolt
Count: 15234
Duration: 24 min
Date: 2026-07-02

Bolt
Count: 16342
Duration: 22 min
Date: 2026-07-01
```

---

# Backend API Specification

---

## Start Session

```
POST /api/sessions/start
```

Request

```json
{
    "name": "Bolt",
    "operator": "John",
    "notes": "Morning Shift"
}
```

Response

```json
{
    "sessionId": 17,
    "status": "running"
}
```

Behavior

* Validate request.
* Ensure no active session exists.
* Create database record.
* Publish `session_started` event.
* Return session information.

---

## Stop Session

```
POST /api/sessions/:id/stop
```

Behavior

* Mark session finished.
* Save end time.
* Save final count.
* Publish `session_stopped`.

---

## Current Session

```
GET /api/sessions/current
```

Response

```json
{
    "sessionId": 17,
    "name": "Bolt",
    "status": "running",
    "count": 1250,
    "fps": 41
}
```

---

## Session History

```
GET /api/sessions
```

Supports:

```
?page=1
?limit=20
?name=Bolt
?date=2026-07-02
```

---

## Session Details

```
GET /api/sessions/:id
```

Returns complete information about one production session.

---

# Redis Communication

Redis should be used for communication between Python and NestJS.

No HTTP requests should be made from Python during inference.

---

## Channel

```
counter.events
```

---

## Session Started Event

Published by NestJS.

```json
{
    "type": "session_started",
    "sessionId": 17,
    "name": "Bolt"
}
```

---

## Session Stopped Event

```json
{
    "type": "session_stopped",
    "sessionId": 17
}
```

---

## Count Event

Published by Python.

```json
{
    "type": "count",
    "sessionId": 17,
    "count": 231,
    "trackId": 45,
    "timestamp": 1751445600
}
```

---

## Health Event

Published periodically by Python.

```json
{
    "type": "health",
    "fps": 41,
    "camera": true,
    "gpuTemperature": 72,
    "cpuTemperature": 51
}
```

---

# Database Schema

## sessions

| Column      | Type      |
| ----------- | --------- |
| id          | UUID      |
| name        | varchar   |
| operator    | varchar   |
| notes       | text      |
| status      | enum      |
| total_count | integer   |
| started_at  | timestamp |
| ended_at    | timestamp |
| created_at  | timestamp |
| updated_at  | timestamp |

---

## session_events (Optional)

| Column     | Type      |
| ---------- | --------- |
| id         | UUID      |
| session_id | UUID      |
| timestamp  | timestamp |
| track_id   | integer   |
| count      | integer   |

This table is optional and should only be implemented if event-level auditing is required.

---

# Python Project Changes

Current project:

```
camera/
counter/
detector/
trackers/
utils/
```

Add:

```
events/
    publisher.py
    schemas.py
    channels.py

state/
    runtime.py
```

---

## runtime.py

Maintain application state.

Example:

```
RuntimeState

active_session_id

session_name

current_count

fps

camera_connected

running

started_at
```

The runtime state should be the single source of truth for the vision process.

---

## publisher.py

Responsible for publishing Redis events.

It should expose methods such as:

* publishCount()
* publishHealth()
* publishStarted()
* publishStopped()

No other module should communicate directly with Redis.

---

# NestJS Modules

Recommended structure

```
src/

modules/

    session/

    counter/

    websocket/

    redis/

    analytics/

    config/

    health/

    database/
```

Each module should follow standard NestJS architecture:

```
controller

service

repository

dto

entity
```

---

# Business Rules

The backend must enforce the following rules.

## Rule 1

A session name is required.

---

## Rule 2

Only one active session can exist.

---

## Rule 3

Counting cannot begin until a session is active.

---

## Rule 4

Stopping a session saves the final count.

---

## Rule 5

Refreshing the dashboard reconnects to the active session.

---

## Rule 6

Historical sessions are immutable.

No historical count should ever be modified after completion.

---

# Future Enhancements

The architecture should support future features without significant refactoring.

Potential additions include:

* User authentication
* Multiple production lines
* PLC integration
* MQTT support
* Product master management
* Shift management
* Export to Excel/PDF
* Barcode or QR code scanning
* Multi-camera support
* Cloud synchronization
* Production analytics dashboard
* Alert notifications
* Role-based access control (RBAC)

---

# Success Criteria

The implementation is considered complete when:

* Operators must enter a product name before counting.
* A session is created and stored in the database.
* Python only performs AI inference and publishes events.
* NestJS manages all business logic and persistence.
* Live counts are delivered to the dashboard via WebSockets.
* Completed sessions are searchable by product name.
* The system supports only one active session at a time.
* The architecture remains event-driven, modular, and scalable for future industrial deployment.