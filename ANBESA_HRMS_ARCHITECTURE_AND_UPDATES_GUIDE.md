# Anbesa Bank HRMS Modernization: Technical Architecture & Master Guide
**Document Version:** 1.0  
**Project:** Anbesa Bank S.C. (`anbesa_hr` on Frappe Framework v15)  
**Target Environment:** `anbesa_demo.local`  
**Motto:** *Let's Go For It! • እንጀምረው!*

---

## Table of Contents
1. [Executive Summary & Real-World Banking Blueprint](#1-executive-summary--real-world-banking-blueprint)
2. [Employee Master Form Engineering](#2-employee-master-form-engineering)
   - [Conditional Visibility (Depends On Mechanics)](#21-conditional-visibility-depends-on-mechanics)
   - [The "Show Dashboard" & Ace Editor Mystery Solved](#22-the-show-dashboard--ace-editor-mystery-solved)
   - [National Bank of Ethiopia (NBE) Amharic Identity](#23-national-bank-of-ethiopia-nbe-amharic-identity)
3. [The 3-Tier Multi-Master Banking Hierarchy](#3-the-3-tier-multi-master-banking-hierarchy)
4. [The Official Employee Dossier Print Engine (From Scratch)](#4-the-official-employee-dossier-print-engine-from-scratch)
   - [Core Frappe Printing Architecture](#41-core-frappe-printing-architecture)
   - [Jinja Templating Rules & Syntax](#42-jinja-templating-rules--syntax)
   - [Bulletproof PDF Rendering & Base64 Asset Embedding](#43-bulletproof-pdf-rendering--base64-asset-embedding)
5. [Corporate Brand Alignment (Black & Anbesa Gold)](#5-corporate-brand-alignment-black--anbesa-gold)
6. [Role-Based Workspaces & Bank Slogan Hero Banner](#6-role-based-workspaces--bank-slogan-hero-banner)
   - [The Two-Persona Routing Architecture](#61-the-two-persona-routing-architecture)
   - [Why the Workspace Looked Empty & How Blocks Work](#62-why-the-workspace-looked-empty--how-blocks-work)
   - [The Slogan Hero Banner (Custom HTML Block)](#63-the-slogan-hero-banner-custom-html-block)
7. [Executive Presentation Rehearsal & Cheat Sheet](#7-executive-presentation-rehearsal--cheat-sheet)

---

## 1. Executive Summary & Real-World Banking Blueprint

Following our strategic intelligence debrief from **Bank of Abyssinia (BoA)**—which modernized over 11,000+ staff on Oracle Fusion Cloud—we established four core design principles for Anbesa Bank:

1. **Air-Gapped Core Banking (CBS) Safety:** Instead of risky live socket APIs between HR and the CBS (Temenos T24), the bank uses Maker-Checker approval workflows to generate audit-ready payroll batch files.
2. **Attendance as Operational Leadership:** Rather than penalizing bank staff with biometric salary docking across 100+ branches, branch managers oversee physical presence, while the HRMS manages leaves, allocations, and shifts.
3. **100% Paperless Auditing:** Regulatory inspections from the National Bank of Ethiopia (NBE) and internal audits require instant electronic retrieval of staff dossiers, salary increments, and guarantors.
4. **Single Anchor Unique Staff ID:** Every staff member has a single identifier (e.g., `LIB/04821`) matching their Bank ID card, payroll ledger, and Core Banking account.

---

## 2. Employee Master Form Engineering

### 2.1 Conditional Visibility (Depends On Mechanics)
To maintain an uncluttered enterprise form, fields that do not apply to active staff (such as resignation dates, exit interviews, and relieving dates) must stay hidden until the employee's status changes.

#### How Frappe Evaluates `Depends On`:
```
┌─────────────────────────────────────────────────────────────┐
│ If string starts with 'eval:'                               │
│   ➔ Runs as JavaScript expression: `doc.status == 'Left'`    │
│   ➔ If TRUE  ➔ SHOW the field/tab                           │
│   ➔ If FALSE ➔ HIDE the field/tab                           │
├─────────────────────────────────────────────────────────────┤
│ If string does NOT start with 'eval:'                       │
│   ➔ Looks for a field literally named that string           │
│   ➔ `doc["doc.status == 'Left'"]` is undefined (FALSE)      │
│   ➔ Permanently HIDES the field/tab!                        │
└─────────────────────────────────────────────────────────────┘
```

* **Correct Formula:** `eval:doc.status == 'Left';`
* **Result:** While an employee is `Active`, the **Employee Exit** tab is completely hidden. Changing the dropdown to `Left` makes the separation tab dynamically appear.

### 2.2 The "Show Dashboard" & Ace Editor Mystery Solved
1. **The Editor Linter Warning:**
   The Customize Form code box uses the Ace Code Editor with JavaScript linting. It mistook `eval:` for a JavaScript loop statement label (`my_label:`) and warned about a missing semicolon. Adding `;` (`eval:doc.status == 'Left';`) satisfies the linter.
2. **The "Connections" Overwrite Bug:**
   On a Frappe `Tab Break`, there is a checkbox named **Show Dashboard**. If checked, Frappe suppresses all normal form fields and injects the badge counters (Connections) into that tab. Only the dedicated `connections_tab` should have this checked. Unchecking it restored the exit fields.

### 2.3 National Bank of Ethiopia (NBE) Amharic Identity
Every Ethiopian commercial bank employee record must store the employee's legal name in Ge'ez/Amharic script.
* **DocType:** `Employee`
* **Fieldname:** `custom_full_nameamharic`
* **Label:** `Full Name (Amharic)`
* **Type:** `Data`
* **In List View:** Checked (`1`) so staff can search and filter in Amharic.

---

## 3. The 3-Tier Multi-Master Banking Hierarchy

To demonstrate full organizational depth, three real personas were created and connected:

```mermaid
flowchart TD
    VP["Dr. Dawit Wolde Ali<br><b>Vice President & Chief Officer</b><br>Staff ID: LIB/00042 • Head Office<br>Guarantor: Amb. Girma Birru (5,000,000 ETB)"]
    BM["Abebe Bikila Debebe<br><b>Branch Manager II</b><br>Staff ID: LIB/01205 • Merkato Branch<br>Guarantor: Tilahun Regassa (1,200,000 ETB)"]
    CSO["Selamawit Hailu Kidane<br><b>Customer Service Officer (CSO)</b><br>Staff ID: LIB/04821 • Merkato Branch<br>Guarantor: Kasu Mathias (598,744 ETB)"]

    VP -->|Reports To| BM
    BM -->|Reports To| CSO
```

### Profile Matrix:
| Attribute | 1. Customer Service Officer | 2. Branch Manager II | 3. Executive VP |
| :--- | :--- | :--- | :--- |
| **Doc Name** | `HR-EMP-00021` | `HR-EMP-00022` | `HR-EMP-00023` |
| **English Name** | Selamawit Hailu Kidane | Abebe Bikila Debebe | Dr. Dawit Wolde Ali |
| **Amharic Name** | ሰላማዊት ሃይሉ ኪዳኔ | አበበ ቢቂላ ደበበ | ዶ/ር ዳዊት ወልዴ አሊ |
| **Staff ID** | `LIB/04821` | `LIB/01205` | `LIB/00042` |
| **Bank Account** | `001108333333` | `001102998877` | `001100004242` |
| **Pension ID** | `PEN-LIB-04821` | `PEN-LIB-01205` | `PEN-LIB-00042` |
| **Birthdate (E.C.)** | 10/09/1971 E.C. | 02/09/1991 E.C. | 03/05/1981 E.C. |
| **Residence** | Akaky Kaliti, Woreda 02 | Kirkos, Woreda 03 | Bole, Woreda 01 |
| **University** | AAU (BA, Accounting) | AAU (BA, Management) | Manchester (PhD, Banking) |
| **Fidelity Bond** | Kasu Mathias (598,744 ETB) | Tilahun Regassa (1.2M ETB) | Amb. Girma Birru (5.0M ETB) |

---

## 4. The Official Employee Dossier Print Engine (From Scratch)

### 4.1 Core Frappe Printing Architecture
When a user clicks **Print** or **PDF**, Frappe merges the document's database JSON with the custom Jinja template and renders it as HTML. For PDF generation, `wkhtmltopdf` converts the HTML into a printable document.

* **Database DocType:** `Print Format`
* **Name:** `Anbesa Bank Employee Master Dossier`
* **Code Location on Disk:**
  `apps/anbesa_hr/anbesa_hr/anbesa_hr/print_format/anbesa_bank_employee_master_dossier/anbesa_bank_employee_master_dossier.html`
* **Setting `standard = "Yes"`:** Binds the database record directly to the filesystem file. Any edit saved in VS Code is immediately reflected in the browser!

### 4.2 Jinja Templating Rules & Syntax

1. **Variables (`{{ doc.field }}`):**
   ```html
   <h1>{{ doc.employee_name }}</h1>
   <div>{{ doc.custom_full_nameamharic }}</div>
   <div>Staff ID: {{ doc.employee_number }}</div>
   ```

2. **Conditionals (`{% if ... %}`):**
   ```jinja
   {% if doc.image %}
     <img src="{{ doc.image }}" class="profile-photo" />
   {% else %}
     <div class="no-photo">NO PHOTO</div>
   {% endif %}
   ```

3. **Child Table Loops (`{% for row in doc.child_table %}`):**
   ```jinja
   {% for g in doc.custom_guarantors_for_employee %}
   <tr>
     <td><strong>{{ g.guarantor_full_name }}</strong></td>
     <td>{{ g.organization }}</td>
     <td class="amount">ETB {{ "{:,.2f}".format(g.guarantee_amount_etb or 0) }}</td>
   </tr>
   {% endfor %}
   ```

4. **Dynamic Database Lookups:**
   ```jinja
   {{ frappe.db.get_value("Employee", doc.reports_to, "employee_name") }}
   ```

### 4.3 Bulletproof PDF Rendering & Base64 Asset Embedding
In Linux/WSL environments, `wkhtmltopdf` can crash with `HostNotFoundError` if an image uses a relative URL (`/assets/...` or `/files/...`) because the renderer attempts an HTTP loopback request to the local domain.

**The Solution:** Encode the logo directly into a Base64 Data URI:
```html
<img src="data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAA..." style="height: 60px;" alt="Logo" />
```
* **Benefits:** Zero external HTTP requests, offline-capable, and 100% reliable PDF exports.

---

## 5. Corporate Brand Alignment (Black & Anbesa Gold)

Anbesa Bank’s official visual identity uses **Corporate Black and Golden Yellow**, not red.

### Brand Palette Specification:
* **Primary Deep Black:** `#111111` / `#1A1A1A`
* **Anbesa Golden Yellow:** `#F5B800` / `#D49B00`
* **Soft Tint (Section Headers):** `#FFF9E6`
* **Corporate Forest Green (Active Status & Amounts):** `#1E7E34`
* **Clean Dark Neutral Borders:** `#E5D9B8` / `#DDDDDD`

### Applied Locations:
1. **Dossier Header & Banners:** Clean black typography, Anbesa Gold Amharic titles and borders.
2. **System Letterhead:** Stamped with `ANBESA BANK • አንበሳ ባንክ • እንጀምረው!` in Black and Gold.
3. **Top Navbar:** Displays the Anbesa Bank emblem and `Anbesa Bank | እንጀምረው!`.

---

## 6. Role-Based Workspaces & Bank Slogan Hero Banner

### 6.1 The Two-Persona Routing Architecture
Frappe directs users upon login to the first accessible workspace based on `sequence_id` and role permissions:

```
[HR User / HR Manager] ➔ Sequence 0.5 ➔ Lands on: Anbesa HR (/app/anbesa_hr)
[Standard Employee]    ➔ Sequence 1.0 ➔ Lands on: Employee Self-Service (/app/home)
```

Non-banking modules (`Manufacturing`, `Stock`, `Buying`, `Selling`, `Assets`, `CRM`) have been set to `is_hidden = 1` to maintain banking security and focus.

### 6.2 Why the Workspace Looked Empty & How Blocks Work
Frappe v15 Workspaces render content using an EditorJS block layout stored in `Workspace.content`. 

* If child tables (`shortcuts` and `links`) are updated in Python without updating the `content` JSON, Frappe cannot match the block names and renders an empty canvas.
* We synced both layers:
  1. **Child Tables:** Storing the database metadata.
  2. **`content` JSON:** Storing the visual grid blocks (`header`, `shortcut`, `spacer`, `card`, `custom_block`).

### 6.3 The Slogan Hero Banner (Custom HTML Block)
Created a standard **Custom HTML Block** named `Anbesa Slogan Hero Banner` embedded at the top of the **Anbesa HR** workspace:

```html
<div style="background: linear-gradient(135deg, #111111 0%, #1e1e1e 65%, #2a2415 100%); 
            border-left: 6px solid #F5B800; border-radius: 8px; padding: 22px 28px;">
  <span style="background: #F5B800; color: #111111; font-weight: 900; font-size: 10.5px; padding: 3px 8px;">
    ANBESA BANK S.C.
  </span>
  <h1 style="color: #FFFFFF; font-size: 26px; font-weight: 900;">
    Let's Go For It! &bull; <span style="color: #F5B800;">እንጀምረው!</span>
  </h1>
  <p style="color: #b0b0b0;">Modernized Banking Operations, Scaled Pay Matrix &amp; 24-Section Employee Master</p>
</div>
```

---

## 7. Executive Presentation Rehearsal & Cheat Sheet

During your executive demonstration, follow this proven walkthrough sequence:

1. **The Entrance (Login & Dashboard):**
   * Log in at `anbesa_demo.local:8000`.
   * Point out the top banner: **"Let's Go For It! • እንጀምረው!"** and the Anbesa Bank navbar.
   * Highlight the live Active Staff counter and the 4 banking control cards.
2. **The 24-Section Employee Master (`/app/employee`):**
   * Open **Selamawit Hailu Kidane** (`HR-EMP-00021`).
   * Show dual calendar support: **10/09/1971 E.C. (1979-05-18 G.C.)**.
   * Show structured Ethiopian address (Region $\rightarrow$ Zone $\rightarrow$ Woreda $\rightarrow$ Kebele).
   * Show the active fidelity guarantor bond (Kasu Mathias, Union PLC, **598,744.00 ETB**).
   * Point out that the **Exit** tab stays hidden because she is active.
3. **The Multi-Tier Org Tree:**
   * Click **Reports To** $\rightarrow$ opens **Abebe Bikila** (Branch Manager II).
   * Click **Reports To** $\rightarrow$ opens **Dr. Dawit Wolde** (Executive VP).
   * Open the **Tree View** to show the live interactive bank organizational chart.
4. **The Audit Proof (Print & PDF):**
   * On Selamawit's profile, click **Print (Ctrl + P)** $\rightarrow$ choose **Anbesa Bank Employee Master Dossier**.
   * Show the Black & Anbesa Gold header, logo, photo, credentials, guarantor bond, and Maker/Checker seal.
   * Click **PDF** to demonstrate instant paperless auditing matching Bank of Abyssinia standards.
