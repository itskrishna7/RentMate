# Project Synopsis

## Project title

**RentMate: Equipment Rental Management System**

## Abstract

RentMate is a web-based equipment rental platform designed for students, individuals, and local equipment owners. It brings equipment listings and rental requests into one system, allowing renters to find items, check listing details, and request rental dates. Owners can manage their listings, review booking requests, and track rentals, while administrators can oversee users, complaints, and reports.

The application is built with Python and Flask, with MySQL 8 and InnoDB providing persistent storage and enforcing data integrity. Booking requests are processed through database transactions and row-level locking to prevent overlapping reservations. The project also demonstrates core Database Management System concepts, including relational design, normalization, constraints, views, stored routines, triggers, transactions, and concurrency control. Payments are simulated for demonstration; the system does not process real payments.

## Introduction

Equipment such as cameras, laptops, projectors, and tools is often needed only occasionally. Renting can be a cost-effective alternative to buying, while equipment owners can make underused items available to others. RentMate is a web-based system that connects these renters and owners through a single platform. It organizes equipment listings, date-based rental requests, owner decisions, and rental records, with administrators supporting the platform through user, complaint, and report management.

## Problem Statement

Renters and equipment owners lack a centralized and reliable way to discover available items, coordinate date-based rental requests, and maintain accurate records of approvals, payments, and returns. Manual and disconnected processes make it difficult to prevent conflicting bookings and keep rental information consistent.

## Description of the Problem

People frequently need equipment such as laptops, cameras, projectors, and tools for a limited period. Purchasing these items for occasional use can be expensive, but finding a suitable item to rent from a nearby owner is not always straightforward. Rental information may be spread across phone calls, messaging applications, social media posts, spreadsheets, or paper records. As a result, renters may have difficulty comparing equipment, understanding rental terms, and confirming whether an item is available for their intended dates.

Informal booking processes also create operational problems. An owner may receive requests from multiple people for overlapping dates without having a reliable shared calendar or reservation record. Listing details and availability can become outdated, and important information about approvals, payments, handovers, returns, or late fees may be incomplete or difficult to retrieve. When a disagreement occurs, the renter and owner may not have a clear record of what was requested, approved, paid, or returned. These issues can lead to duplicated bookings, wasted time, misunderstandings, and reduced trust between participants.

Equipment owners need a convenient way to publish and maintain item information, review rental requests, manage maintenance periods, and track their rentals. Renters need a clear process to discover equipment, request a date range, follow the request decision, and see the rental through payment and return. Administrators also need visibility into users, complaints, and overall activity. Handling these responsibilities through separate, manual processes makes coordination harder and offers limited support for consistent record keeping.

The central problem addressed by RentMate is the lack of a single, organized system for managing the equipment rental lifecycle and its related records. The system brings listings, users, bookings, payments, maintenance, reviews, and complaints into a relational database, with role-based workflows for renters, owners, and administrators. Database constraints and transactional booking logic help protect data consistency, while row-level locking is used to check for conflicting reservations when requests are made. This provides a structured way to reduce booking conflicts and maintain a traceable rental history. Payments in the project are simulated and are not processed through a real payment service.

## Objectives

- Design a normalized relational database for equipment rental operations.
- Provide role-based workflows for renters, owners, and administrators.
- Enable equipment listing, search, booking requests, and owner decisions.
- Maintain reliable booking records using constraints, transactions, and locking.
- Demonstrate practical DBMS concepts through the application and SQL exercises.

## Proposed system and modules

RentMate provides account registration and sign-in, equipment browsing and filtering, and listing details for renters. A renter can request a date range and follow the booking through approval, simulated payment, rental start, return, and review. Owners can create and update listings, schedule maintenance, and approve or reject requests. Administrators can manage categories and user status, review complaints, and view reports.

The database stores users and roles, equipment and categories, bookings, payments, maintenance periods, reviews, complaints, and audit records. A stored procedure validates booking dates and checks for conflicting reservations inside a transaction before inserting a request.

## Technology stack

- **Frontend:** HTML, CSS, Bootstrap, and JavaScript
- **Backend:** Python and Flask
- **Database:** MySQL 8 with InnoDB
- **Database tools:** MySQL Workbench

## Methodology

The project follows a database-centered design approach. Requirements are mapped to relational entities and relationships; the schema is normalized and protected with keys, constraints, and role permissions. Flask routes and services provide the user workflows, while parameterized SQL and stored database objects implement data access and integrity rules. Application tests and SQL smoke tests are used to verify key behavior.

## Expected outcome

The result is a functional rental-management application that centralizes listings and booking records while demonstrating how database design, transactions, and concurrency controls support a practical web application.

## Keywords

Equipment rental, Flask, MySQL, relational database, transactions, concurrency control, role-based access.
