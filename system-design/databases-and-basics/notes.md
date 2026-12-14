# System Design Basics

**Source:** Self-study

## Key Concepts

- System Design
  - Designing a software
    - Decide
      - Architecture
      - components
      - modules
- how to approach system design
  - Understand the requirements
    - break into features
      - break into components

- how to know when to stop
  - system broken into components
  - clarity
  - each component
    - has its own exclusive responsibility
    - high level technicalities figured out
      - database and caching
      - scaling and fault tolerance
      - async processing
      - communication: TCP/IP, UDP, HTTP, GRPC, Web socket
    - is scalable: horizontally scalable
    - is fault tolerant
    - is available

- picking the right DB
    - what data to be stored
      - structured
      - semi structured
      - unstructured
    - how much data
    - access pattern
