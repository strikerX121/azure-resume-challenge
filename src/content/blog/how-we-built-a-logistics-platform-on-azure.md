---
title: "How We Built a Logistics Platform on Azure: From WhatsApp to a Production System"
description: "Antonio-led, team-delivered client work connecting SASSI's customer pre-alerts, warehouse receiving, invoices and shipping workflows on Azure."
pubDate: 2026-04-28
category: "Cloud & Azure"
tags: ["azure", "logistics", "saas", "n8n", "case-study"]
image: /images/blog/how-we-built-a-logistics-platform-on-azure.jpg
draft: false
---

SASSI is a Trinidad-based package-forwarding business. Under ARC Cloud Consulting, I led scoping, cloud architecture and delivery coordination for a client platform built with application, design and automation contributors.

Before this client-platform work, the forwarding workflow relied on WhatsApp, spreadsheets and phone calls. A typical sequence looked like this:

A client messages on WhatsApp to say a package is on the way. The team logs it in a spreadsheet. The package arrives at the US warehouse. Someone updates the spreadsheet. The client asks for an update and someone manually replies. The shipment arrives in Trinidad. The client is notified by hand. An invoice is created in Google Docs. Payment is tracked in a separate spreadsheet.

As the business grew, each additional shipment created more information for staff to reconcile across those tools.

## The Ask

SASSI's founder came to us with a clear brief: stop drowning in manual work. Every new client added linearly to the operational burden. Notifying 50 clients about their shipments took the same effort as notifying 5, because every notification was a manual action.

The platform we were asked to build needed to handle the full forwarding workflow: clients pre-alert the team about incoming packages, packages arrive and get received into inventory, invoices get generated, clients pay, shipments go out.

The value was connecting routine information across the workflow while keeping business decisions and exceptions with the people responsible for them.

## What We Built

The SASSI Logistics Platform is a custom client web application on Azure. I led project scoping, hands-on cloud architecture and engineering, delivery coordination and customer success. Naeem was the primary application developer on the SASSI account. Rakib Hasan contributed UI/UX and user-portal design. The support automation was team-delivered. SASSI is the shipping business; this is not a logistics software product offered for sale here.

- Client portal: customer pre-alerts, package information, invoices, wallet and payment information in one place.
- Admin portal: staff workflows for receiving and matching packages, managing pre-alerts, invoicing and reporting.
- SNS (Shop & Ship): purchase-on-behalf requests for US vendor purchases and shipping to Trinidad.
- Warehouse update: the client acknowledged visible updates in October 2026. Follow-up fixes and client review remain open.

## The Architecture Decisions That Mattered

Everything runs on Azure. We made that choice early for a few reasons: the client needed enterprise-grade reliability, we had deep Azure expertise.

The infrastructure sits behind Azure Front Door, which handles SSL termination and provides basic WAF protection. We learned the value of this the hard way: early in deployment, bots hitting the frontend caused CPU spikes that were impacting real users. Front Door was part of the infrastructure approach used to address unwanted frontend traffic. This article is not a current performance benchmark.

The database is PostgreSQL on Azure. We chose PostgreSQL over Cosmos DB because the relational model fit the data: packages have owners, owners have invoices, invoices have line items. A document database would have made these relationships more complex to query.

Azure App Service handles the backend. The frontend is static (served from Azure Blob Storage behind Front Door). This split means the static assets are globally cached and the API layer scales independently.

## The AI Support Chatbot

The support workflow was designed around a request, a duplicate check, ticket creation, assignment, team notification and a customer reference. It uses n8n orchestration with Trello and Slack integrations, delivered by the team.

The duplicate check is part of the design, not a guarantee that no duplicate ticket can occur. The workflow routes requests to the delivery team; I remain the customer point of contact. This account does not quantify support-time savings or imply that customer support runs without human oversight.

## Platform boundaries and current status

Customer accounts, wallet information and package history are connected within SASSI's client platform. This article does not establish a separate-business multi-tenant SaaS model or a current active-user count.

SASSI is the client and the shipping operator. Antonio-led cloud and delivery work was combined with application, design and automation contributions from the team. The October 2026 warehouse updates still have follow-up fixes and client review open. The case study carries the fuller responsibility and status account.

## The Lesson

A useful operational platform connects the places where information was being copied and reconciled by hand. The design question is not how to remove every person from the process. It is which routine steps can be handled consistently, where exceptions need judgement, and who remains accountable when something goes wrong.

For SASSI, that meant designing around the forwarding workflow and coordinating cloud, application, design and automation work as a team. A similar engagement starts with the client's own process, constraints and responsibilities.
