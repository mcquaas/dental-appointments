AI Dental Appointment System — Technical Development Brief

Project Overview

The objective is to build a web application integrated with an AI triage agent and WhatsApp messaging that allows dental clinics to automate patient triage and appointment scheduling.

The system will:
	1.	Conduct AI-driven dental triage through conversational interaction.
	2.	Allow patients to book appointments in a Calendly-style interface.
	3.	Work through both web chat and WhatsApp messaging.
	4.	Send automated reminders before appointments.
	5.	Provide a dentist administrative dashboard.
	6.	Be architected so it can evolve into a multi-clinic SaaS platform.

⸻

Core User Experience

Patient Flow

Step 1 — Entry

Patients can start interaction through:

• Website chat interface
• WhatsApp message

⸻

Step 2 — AI Triage Conversation

The AI agent asks structured questions to understand the patient’s dental problem.

Example conversation:

What is your dental problem?
	1.	Tooth pain
	2.	Cleaning
	3.	Cavity
	4.	Emergency
	5.	Other

Follow-up questions:

How long have you had this problem?
Is there swelling?
Is there bleeding?
Which tooth hurts?

The AI generates:

• preliminary diagnosis
• urgency classification
• treatment category

⸻

Step 3 — Patient Registration

The system collects:

Name
Phone number
Email
Age (optional)

⸻

Step 4 — Appointment Booking

The patient selects an available appointment slot using a Calendly-style booking interface.

Available actions:

Select date
Select time
Confirm appointment

The scheduling engine will be powered by Cal.com (self-hosted).

⸻

Step 5 — Confirmation

The patient receives confirmation through WhatsApp.

Example message:

Your appointment is confirmed.

Date: Tuesday
Time: 16:30
Location: Dental Clinic

⸻

Step 6 — Reminder Notifications

Automated reminders are sent:

24 hours before the appointment
3 hours before the appointment

⸻

Dentist Workflow

Dentists access an administrative dashboard.

Features include:

Calendar

View daily schedule
View upcoming appointments
Reschedule or cancel appointments

Patients

Patient list
AI triage history
Consultation notes

Availability Settings

Configure working days
Configure working hours
Configure appointment duration

Notifications

When a new appointment is created, the dentist receives a WhatsApp notification.

Example:

New appointment scheduled

Patient: Juan Pérez
Reason: Tooth pain
Urgency: Medium
Time: 16:30

⸻

System Architecture

High-Level Architecture

Frontend
Next.js

Backend API
FastAPI (Python)

AI Agent
Haystack

Scheduling Engine
Cal.com (self-hosted)

Messaging
WhatsApp Cloud API

Database
PostgreSQL

Background Workers
Redis + Celery

⸻

Logical System Flow

Patient
↓
Chat interface (Web or WhatsApp)
↓
AI triage agent
↓
Urgency classification
↓
Scheduling system (Cal.com)
↓
Appointment stored in database
↓
Notifications sent
↓
Dentist dashboard updated

⸻

Frontend

Framework

Next.js
React
TailwindCSS

Frontend Modules

Landing page
Chat interface
Booking interface
Appointment confirmation page
Dentist dashboard

⸻

Backend

Framework

FastAPI
Python 3.11+

Backend Project Structure

app

api
patients
appointments
triage
whatsapp
auth

services
triage_agent
scheduler
notifications

models
database_models

workers
reminder_jobs
notification_jobs

⸻

Core API Endpoints

POST /triage/start
POST /triage/answer
POST /patients/create
POST /appointments/create
GET /appointments/availability
POST /appointments/cancel
POST /webhooks/whatsapp

⸻

AI Triage Agent

Framework

Haystack

Haystack will be used to build modular AI pipelines and agents fully in Python.

Agent Workflow

Start conversation
Collect symptoms
Ask follow-up questions
Classify urgency
Collect patient data
Call booking tool

⸻

Urgency Categories

The AI agent must classify the case as one of the following:

Emergency
Urgent
Normal
Cosmetic

Example classification logic

Severe pain plus swelling → Emergency
Moderate pain → Urgent
Cleaning request → Normal
Cosmetic treatment → Cosmetic

⸻

Agent Tools

The AI agent will call backend tools.

Available tools:

create_patient
get_availability
create_appointment
send_confirmation
send_whatsapp

Example tool signatures:

create_patient(name, phone, email)

get_availability(date_range)

create_appointment(patient_id, slot)

send_whatsapp(phone, message)

⸻

Scheduling System

Scheduler

Cal.com self-hosted

Capabilities

Configure dentist availability
Generate appointment slots
Handle time zones
Integrate with external calendars
Provide embeddable booking interface

Integration methods

Cal.com API
or
Cal.com embed widget

⸻

WhatsApp Integration

API

WhatsApp Business Cloud API

Supported events

Incoming patient messages
Appointment confirmations
Reminder messages
Dentist notifications

Webhook endpoint

POST /webhooks/whatsapp

Messaging flow

Patient message
↓
Webhook receives message
↓
AI triage agent processes message
↓
System generates response
↓
Reply sent through WhatsApp

⸻

Database

Database Engine

PostgreSQL

⸻

Table: patients

id
name
phone
email
created_at

⸻

Table: triage_sessions

id
patient_id
answers_json
urgency
diagnosis
created_at

⸻

Table: appointments

id
patient_id
triage_id
date
time
status
notes
created_at

⸻

Table: dentist_settings

id
clinic_name
timezone
working_hours
slot_duration

⸻

Reminder System

Worker Infrastructure

Celery
Redis

Reminder Workflow

Appointment created
↓
Reminder jobs scheduled
↓
WhatsApp reminders sent

Reminder schedule

24 hours before appointment
3 hours before appointment

⸻

Dentist Dashboard

Calendar

Monthly view
Daily view
Appointment management

Patients

Patient list
Triage history
Consultation notes

Availability

Working days
Working hours
Slot duration

⸻

Security

The system must include:

JWT authentication
Rate limiting
Input validation
Secure secret storage
Encrypted credentials
HIPAA-style patient data protection

⸻

Repository Structure

dental-ai-receptionist

backend
fastapi_app

frontend
nextjs_app

agent
haystack_pipelines

infra
docker
kubernetes

⸻

Infrastructure

Development Deployment

Docker
Docker Compose

Production Deployment (optional)

Kubernetes
AWS ECS
Google Cloud Run

⸻

MVP Scope

The minimum viable product must include:

AI triage conversation
Appointment booking
WhatsApp messaging
Automated reminders
Dentist dashboard

Estimated development time: 3–4 weeks.

⸻

Future Roadmap

Phase 2 features

Multi-clinic SaaS architecture
Online payments
Patient medical records
Analytics dashboard
Insurance integration
Tele-dentistry

⸻

Initial Development Tasks

The development agent should generate:

FastAPI backend
Next.js frontend
PostgreSQL schema
Haystack triage pipeline
Cal.com integration
WhatsApp webhook service
Docker development environment

End of Technical Brief.