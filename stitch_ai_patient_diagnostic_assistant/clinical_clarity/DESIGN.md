---
name: Clinical Clarity
colors:
  surface: '#f3faff'
  surface-dim: '#c7dde9'
  surface-bright: '#f3faff'
  surface-container-lowest: '#ffffff'
  surface-container-low: '#e6f6ff'
  surface-container: '#dbf1fe'
  surface-container-high: '#d5ecf8'
  surface-container-highest: '#cfe6f2'
  on-surface: '#071e27'
  on-surface-variant: '#43474a'
  inverse-surface: '#1e333c'
  inverse-on-surface: '#dff4ff'
  outline: '#73787b'
  outline-variant: '#c3c7cb'
  surface-tint: '#526069'
  primary: '#526069'
  on-primary: '#ffffff'
  primary-container: '#e3f2fd'
  on-primary-container: '#606f78'
  inverse-primary: '#bac9d3'
  secondary: '#4c56af'
  on-secondary: '#ffffff'
  secondary-container: '#959efd'
  on-secondary-container: '#27308a'
  tertiary: '#1b6d24'
  on-tertiary: '#ffffff'
  tertiary-container: '#c4ffbb'
  on-tertiary-container: '#2d7c31'
  error: '#ba1a1a'
  on-error: '#ffffff'
  error-container: '#ffdad6'
  on-error-container: '#93000a'
  primary-fixed: '#d6e5ef'
  primary-fixed-dim: '#bac9d3'
  on-primary-fixed: '#0f1d25'
  on-primary-fixed-variant: '#3b4951'
  secondary-fixed: '#e0e0ff'
  secondary-fixed-dim: '#bdc2ff'
  on-secondary-fixed: '#000767'
  on-secondary-fixed-variant: '#343d96'
  tertiary-fixed: '#a3f69c'
  tertiary-fixed-dim: '#88d982'
  on-tertiary-fixed: '#002204'
  on-tertiary-fixed-variant: '#005312'
  background: '#f3faff'
  on-background: '#071e27'
  surface-variant: '#cfe6f2'
typography:
  headline-lg:
    fontFamily: Manrope
    fontSize: 32px
    fontWeight: '700'
    lineHeight: '1.2'
  headline-md:
    fontFamily: Manrope
    fontSize: 24px
    fontWeight: '600'
    lineHeight: '1.3'
  body-lg:
    fontFamily: Inter
    fontSize: 18px
    fontWeight: '400'
    lineHeight: '1.6'
  body-md:
    fontFamily: Inter
    fontSize: 16px
    fontWeight: '400'
    lineHeight: '1.5'
  label-sm:
    fontFamily: Inter
    fontSize: 13px
    fontWeight: '600'
    lineHeight: '1'
    letterSpacing: 0.02em
rounded:
  sm: 0.25rem
  DEFAULT: 0.5rem
  md: 0.75rem
  lg: 1rem
  xl: 1.5rem
  full: 9999px
spacing:
  unit: 4px
  xs: 4px
  sm: 8px
  md: 16px
  lg: 24px
  xl: 48px
  container-max: 1280px
  gutter: 24px
---

## Brand & Style

This design system centers on a **Corporate / Modern** aesthetic tailored for the high-stakes medical field. The brand personality is grounded, clinical, and reassuringly precise. It seeks to evoke a sense of calm authority and effortless accessibility, ensuring that complex AI-driven data feels manageable and human-centric.

The visual direction utilizes a "Clean Clinical" approach: heavy use of white space to reduce cognitive load, a focus on structural clarity, and subtle depth to guide the user's eye toward critical diagnostic information. It prioritizes WCAG 2.1 accessibility standards to ensure inclusivity for patients and practitioners alike.

## Colors

The palette is anchored by a high-contrast relationship between **Soft Blue** and **Deep Navy**. 

- **Primary (Soft Blue):** Used for large surface areas, background tints, and non-critical interactive states. It provides a soothing, airy foundation.
- **Secondary (Deep Navy):** Reserved for high-contrast elements, primary typography, and call-to-action buttons. It provides the "trust" anchor and ensures legibility.
- **Tertiary (Clinical Green):** A supplementary color specifically for positive diagnosis results and "healthy" indicators.
- **Neutral (Slate Gray):** Used for secondary text and borders to maintain a professional, non-distracting environment.
- **Semantic Red (#C62828):** Essential for critical alerts and urgent medical flags.

## Typography

The design system employs a dual-font strategy. **Manrope** is used for headlines to provide a modern, refined, and slightly more geometric character that feels premium and technologically advanced. **Inter** is utilized for all body copy, medical records, and labels due to its exceptional legibility at small sizes and its neutral, systematic feel.

All type scales follow a 4px baseline grid to maintain vertical rhythm. Line heights are generous—specifically for medical history logs—to prevent visual crowding.

## Layout & Spacing

The layout utilizes a **Fixed Grid** model for desktop views (12 columns) and a **Fluid Grid** for mobile devices (4 columns). The spacing rhythm is strictly based on increments of 8px (4px for micro-adjustments).

Large margins and padding are applied to medical history cards and chat interfaces to ensure the UI feels "breathable." In diagnosis sections, specific attention is paid to negative space to separate "Summary" from "Detailed Findings," preventing information overload.

## Elevation & Depth

Hierarchy is established through **Tonal Layers** and **Ambient Shadows**. 

1.  **Level 0 (Base):** Pure White (#FFFFFF) or the Primary Soft Blue (#E3F2FD) at 20% opacity for the main background.
2.  **Level 1 (Cards):** White surfaces with a very soft, diffused shadow (0px 4px 20px rgba(26, 35, 126, 0.05)).
3.  **Level 2 (Modals/Popovers):** White surfaces with a slightly more pronounced shadow and a 1px Soft Blue border to define edges against the background.

Shadows are never harsh; they use a tint of the Deep Navy rather than pure black to maintain a cohesive, "liquid" feel.

## Shapes

The design system uses a **Rounded** shape language to appear approachable and modern. 

- **Standard Buttons & Inputs:** 0.5rem (8px) corner radius.
- **Medical History Cards:** 1rem (16px) corner radius to create a distinct, containerized look.
- **Chat Bubbles:** Mixed radius; 1rem (16px) on three corners with a sharper 0.25rem (4px) corner pointing toward the speaker to indicate directionality.

## Components

### Chat Bubbles
- **AI Response:** Soft Blue background, Deep Navy text. Aligned left.
- **User Input:** Deep Navy background, White text. Aligned right.
- *Styling:* Bubbles should have a maximum width of 75% of the container to maintain a vertical conversation flow.

### Medical History Cards
- **Structure:** 1px solid border (#CFD8DC), white fill, 16px padding.
- **Header:** Features a label-sm date and a bold headline-md for the visit reason.
- **Indicators:** Use small, colored chips (Pill-shaped) for status like "Reviewed" or "Pending."

### Diagnosis Result Sections
- **Summary Box:** Use a subtle gradient from White to Soft Blue.
- **Confidence Scores:** Represented by linear progress bars using Tertiary Green.
- **Action Items:** Deep Navy primary buttons for "Download Report" or "Consult Specialist."

### Input Fields & Controls
- **Inputs:** 2px solid border on focus (Deep Navy). 
- **Checkboxes:** Square with rounded-sm corners, filling with Deep Navy and a white checkmark when active.
- **Buttons:** Primary buttons use Deep Navy with white text; Secondary buttons use a transparent background with a Deep Navy 2px border.