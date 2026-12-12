# The AI & Copilot Staff Readiness Checklist

A practical working guide for choosing a safe, useful staff pilot.

Antonio Cumberbatch
Cloud Solutions Architect | Automation & Integration | Technical Delivery
ARC Cloud Consulting
Edition: December 12, 2026

## Adoption Over Access

Giving staff access is not the same as helping them do better work. Before expanding a Copilot rollout, identify a real task, confirm the right experience and permissions, teach people how to review the result, and name who owns the next decision.

This checklist is for business owners, department leads, IT administrators and staff champions preparing a pilot or reviewing one already under way. Complete it together. It is a planning aid, not a Microsoft certification, security audit, legal opinion, licensing quote or guarantee of productivity.

## How to use it

For each numbered check, record: Ready, Needs work, Unknown, or Not applicable. Add the evidence, the responsible person and the next action. Use Not applicable only with a reason. A setting you assume exists is Unknown, not Ready. Keep sensitive evidence inside your organization; this worksheet does not need passwords, customer records or exported chat histories.

Use a separate line or a copy of this record for every check:
Check number: ____  Status: ____
Evidence and date, using an internal reference rather than confidential content: ____
Responsible person: ____  Next action: ____  Review point: ____

Do not add up a readiness score. A serious access or data-handling problem cannot be cancelled out by several easy checks. Work through the sections, then use the decision worksheet at the end.

## A. Choose the task before the tool

1. Name one repeatable staff task and its current friction.
Evidence: a plain-language description, who does it, its frequency and a recent example without private data. Start with something bounded, such as drafting an internal update from approved notes. If nobody can describe the task, interview the staff who do it before buying more access.

2. Define a useful result and a human quality check.
Evidence: a sample acceptable output, the person who reviews it and what makes it usable. For a summary, check factual accuracy, missing actions, correct owners and source traceability. Do not define success as merely producing text.

3. Set a safe boundary for the pilot.
Evidence: named pilot staff, permitted tasks and excluded actions. Keep medical, legal, personnel, financial and other consequential decisions under the appropriate professional and organizational controls. Do not allow a draft assistant to silently become an autonomous sender, approver or payment agent.

4. Record the starting point.
Evidence: a small, dated set of comparable tasks measured before the pilot. Record effort including review, error/rework, output quality and staff experience. Do not invent a productivity baseline or treat an estimate as measured time saved.

## B. Confirm the experience, identity and licensing

Microsoft's current documentation uses Microsoft Copilot and Microsoft Copilot Chat for experiences previously called Microsoft 365 Copilot and Microsoft 365 Copilot Chat. Some interfaces and licenses retain the older names. In this guide, Copilot means the workplace experience your organization actually approves, not every product carrying that name. [M1, M2]

5. Identify exactly what each pilot user will use.
Evidence: product/experience, sign-in account, app, device and intended task. Distinguish workplace Copilot Chat, licensed Copilot capabilities, agents and personal-account experiences. Do not assume a personal subscription provides your organization's workplace controls. [M1, M3]

6. Check entitlements for the actual task, not just the word Copilot.
Evidence: your administrator's record of assigned licenses and a successful authorized test of the intended feature. Microsoft's current guidance says eligible Copilot Chat users do not require a Microsoft Copilot license; licensed Copilot capabilities do. App-specific experiences also depend on the user's app/service licenses and tenant configuration. Do not assume every chat user has the same work-data or in-app capabilities. [M1, M2]

7. Check additional usage and cost before enabling agents.
Evidence: approved agent list, permitted data/actions, licensing or usage-billing basis, budget owner and a stop control. Some agent capabilities are usage-billed. Confirm current terms for the exact experience instead of assuming chat access includes every agent or unlimited usage. Do not enable billing as part of completing this worksheet. [M2]

8. Verify sign-in and technical prerequisites with IT.
Evidence: work or school Microsoft Entra ID sign-in, required apps, supported clients and a successful test from the staff member's usual device/network. Mailbox-grounded experiences require the relevant Exchange Online setup. Ask IT to check current Microsoft requirements and security policy; do not disable protections just to make a demo work. [M1]

## C. Know which information can be used

9. Name approved data sources and their owners.
Evidence: a source inventory with purpose, owner, current location and intended pilot users. Identify the authoritative policy or document, not a folder full of competing versions. Use public or synthetic material for initial training when private content is unnecessary.

10. Review access and sharing before expanding discovery.
Evidence: IT/data-owner review of permissions, broad sharing links, guests and former staff access for the chosen sources. Microsoft says Copilot surfaces organizational information the user has permission to view. That does not make existing oversharing safe. Fix inappropriate access rather than relying on a prompt to hide it. [M4]

11. Write a plain-language data-use rule.
Evidence: approved examples of what staff may and may not paste, upload or connect. Include patient/customer data, personal information, contracts, financial records and credentials where relevant. Being able to open a file does not automatically mean it is appropriate to use in every AI task.

12. Confirm protection, logging and retention for the chosen experience.
Evidence: IT/privacy review of the account, experience, relevant contractual terms and actual policies. Microsoft says workplace Copilot Chat offers enterprise data protection and that prompts/responses are not used to train underlying foundation models; interactions can still be logged and retained. Specific controls depend on the subscription and configuration. Do not tell staff their chats are unrecorded or that enterprise data protection removes all risk. [M3, M4]

13. Review web search, connected services and agents separately.
Evidence: approved settings and a documented decision about sending information beyond the immediate task. Generated web search queries sent to Bing have different handling from prompts/responses in Microsoft 365. Agents and connected services also need their own permissions and terms reviewed. A protected workplace chat is not blanket approval for every connection. [M3, M4]

## D. Give the rollout an accountable owner

14. Name the sponsor and the person running the pilot.
Evidence: someone who can make the business decision and someone responsible for staff support, issue tracking and review. Do not make every difficulty a problem for an unnamed IT team.

15. Set an escalation and stop process.
Evidence: where staff report wrong answers, unintended exposure, unsafe instructions or unexpected charges; who can pause access or a connected agent; and when to use the existing security incident process. Do not paste sensitive incident material into a public help channel.

16. Agree the review point and expansion authority.
Evidence: a chosen review date or completion milestone, the people attending, and who may approve further licenses, sources or actions. Pilot participation does not authorize organization-wide rollout.

17. Explain the staff purpose and boundaries.
Evidence: a short briefing covering the task, permitted use, human review, how feedback is used and what is not being measured. Follow organizational privacy and employment policies. Do not quietly turn training into individual surveillance.

## E. Teach usable prompting and verification

18. Teach Goal, Context, Source, Expectation.
Evidence: each pilot participant can explain the task, audience/constraints, approved source and output format. Antonio uses the mnemonic Good Chefs Sauté Evenly. A source instruction is useful, but it is not a security boundary or a guarantee the model will obey it.

19. Practise on an approved example.
Use this exercise with synthetic notes, not private client material:

Source notes:
- The demonstration team tested the staff portal on Tuesday.
- Two sign-in issues remain open.
- The next step is an IT review. No completion date has been agreed.

Prompt:
Draft an internal pilot update for a department manager. Use only the demonstration notes above. Write three bullets: completed work, open issues and next action. Do not add dates, owners or outcomes that are not in the notes. If something is missing, say it is not provided.

Reviewer check: did the output preserve the two unresolved issues and avoid inventing a delivery date? If it did not, correct it before use and record the failure. Even a successful demonstration is not proof every real task will work.

20. Check the answer against the source.
Evidence: staff can locate the original supporting text, verify names/numbers/dates, identify omissions and reject an unsupported statement. A citation or fluent explanation is not proof by itself. Ask for supporting evidence and limitations, then inspect the source directly. [M4]

21. Keep human approval where the consequence sits.
Evidence: a named reviewer before a result is shared externally, used for a consequential decision, or turned into an action. Test that users know when to stop. Do not accept a tool's confidence as authorization.

22. Make support practical for different staff roles.
Evidence: a short task-specific guide, accessible training format, a place to ask questions and a way to revisit a failed example. A feature tour and a single enthusiastic champion are not an adoption plan.

## F. Evaluate actual work and decide what happens next

23. Compare like-for-like tasks, including review effort.
Evidence: dated examples from the same task type, manual baseline, assisted effort including corrections and final quality. Report the sample and limitations. A faster draft that takes longer to verify is not automatically an improvement.

24. Record failures as well as useful results.
Evidence: a short issue log covering wrong sources, invented details, omissions, access problems, staff friction and unexpected cost. Use redacted descriptions. Do not retain confidential prompts just to make a marketing case study.

25. Separate availability, use and value.
Evidence: who could access the experience, whether they used it for the chosen task, and whether the reviewed result helped. Follow your organization's privacy rules when looking at usage. Logins and prompt counts alone do not establish useful work or return on investment.

26. Agree a decision with conditions, not a victory label.
Evidence: the sponsor chooses pause/remediate, a bounded pilot, or limited expansion based on the worksheet below. Record unresolved issues, owners and the next review point. Expansion must remain within approved permissions, licensing, budget and task boundaries.

## Decision worksheet

Organization/team: ____
Pilot lead and sponsor: ____
Task and intended Copilot experience: ____
Approved sources and pilot users: ____
Human reviewer and approval boundary: ____
Baseline evidence and pilot evidence references: ____

Choose one:
- Pause and remediate: the task, access, data-use rule, licensing, accountability or review process is unclear or unsafe. Record what must change before testing.
- Run a bounded pilot: the chosen users/task have verified access, permitted data, human review, an issue/stop process and an agreed evaluation plan. This does not certify the whole organization as ready.
- Expand only the validated use case: evidence supports this task for these users and sources, unresolved risks have an owner, and the sponsor approves the change. Other departments and tasks need their own review.

Top gaps, maximum three:
1. Gap: ____  Evidence: ____  Owner: ____  Next action: ____
2. Gap: ____  Evidence: ____  Owner: ____  Next action: ____
3. Gap: ____  Evidence: ____  Owner: ____  Next action: ____

Decision and reason: ____
What remains explicitly out of scope: ____
Approved next action and responsible person: ____
Review point: ____

Safety gate: do not expand while there is unresolved inappropriate access to the pilot's data, unapproved sensitive-data handling, unclear licensing/billing, no accountable lead, or no human-review/stop process. Resolve those gaps first. This is a conservative planning rule for this worksheet, not a Microsoft compliance standard.

## Want help deciding what to address first?

If you have completed the checklist and the next step is still unclear, send a short outline of your team's situation. Include the task you want to improve, the Copilot experience you use or are considering, the roles involved and your three main gaps. Do not send passwords, patient/customer records or private documents.

An initial conversation can clarify whether the issue is readiness, staff adoption or a wider workflow problem, and whether a separately scoped engagement makes sense. It does not include a tenant audit, licensing determination, written assessment, configuration changes or implementation. Any further work needs an agreed scope and commercial terms first.

I review project enquiries personally. If there is a fit, we can arrange a conversation. No booking availability, response time or delivery date is promised by this checklist.

Read this checklist online:
https://www.antoniocumberbatch.com/resources/ai-copilot-staff-readiness-checklist/

Discuss your team's Copilot readiness:
https://www.antoniocumberbatch.com/contact/

Explore AI Adoption & Copilot Enablement:
https://www.antoniocumberbatch.com/services/#copilot-enablement

Read the prompt framework:
https://www.antoniocumberbatch.com/blog/good-chefs-saute-evenly-copilot-prompt-framework/

## Microsoft references and limitations

Primary Microsoft sources checked December 12, 2026:
- M1: Microsoft Copilot requirements. https://learn.microsoft.com/en-us/copilot/microsoft-365/microsoft-copilot-requirements
- M2: Microsoft Copilot overview. https://learn.microsoft.com/en-us/copilot/plan/copilot-overview
- M3: Privacy and protections for Microsoft Copilot Chat. https://learn.microsoft.com/en-us/copilot/plan/privacy-and-protections
- M4: Data, Privacy, and Security for Microsoft Copilot. https://learn.microsoft.com/en-us/copilot/microsoft-365/microsoft-365-copilot-privacy
- M5: What you need to use Microsoft Copilot. https://learn.microsoft.com/en-us/copilot/microsoft-365/microsoft-365-copilot-licensing

Licensing, naming, availability and features can change. Ask your administrator or licensing provider to confirm the exact experience, app/service entitlements, current Product Terms and any usage charges before purchasing or assigning access. This checklist intentionally does not quote prices or prescribe a plan. Microsoft 365 service protections do not determine whether your particular use meets your legal or regulatory obligations. Follow your organization's policies and obtain qualified advice where needed.

This is an independent planning resource by Antonio Cumberbatch, not Microsoft approval of your rollout. Keep completed worksheets within your organization unless you deliberately choose to share a redacted summary.
