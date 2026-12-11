# Diagnoskin Front: the interface

> The Diagnoskin user interface: one photo, a few words about your skin, and cosmetic products recommended for you.

This repository contains the Diagnoskin web app. Users upload a photo of their face and describe their needs. The app then calls the models' API and displays their skin type along with a selection of suitable products.

The models and the API live in the [`diagnoskin`](../diagnoskin) repository.

Built as part of Le Wagon's Data Science & AI bootcamp.

---

## Table of contents

- [User journey](#user-journey)
- [Architecture](#architecture)
- [Stack](#stack)

---

## User journey

1. **Photo**: the user uploads or takes a photo of their face.
2. **Description**: they write a few words about what bothers them (e.g. "tight skin, a few blemishes").
3. **Diagnosis**: the app shows the detected skin type and the identified needs.
4. **Recommendations**: it presents a selection of cosmetic products suited to their profile.

---

## Architecture

```
┌──────────────────────┐         HTTP requests         ┌──────────────────────┐
│   diagnoskin-front   │  ─────────────────────────▶   │   diagnoskin API     │
│                      │   photo + text                │                      │
│   web interface      │                               │  image model         │
│                      │  ◀─────────────────────────   │  text model          │
│                      │   skin type, needs,           │  recommendation      │
│                      │   recommended products        │                      │
└──────────────────────┘                               └──────────────────────┘
```

The front end does not embed any model: it sends the user's inputs to the API and formats the results.

---

## Stack

|                   |                                     |
| ----------------- | ----------------------------------- |
| **Framework**     | Streamlit                           |
| **Language**      | Python 3.12                         |
| **Communication** | HTTP requests to the diagnoskin API |
| **Hosting**       | Streamlit Community Cloud           |


