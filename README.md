Distributed File Storage System

A Fault-Tolerant and Scalable Distributed Storage Solution

<p align="center">
  **SCx61 – Distributed Systems | Team Foxes**
</p>

⸻

1. Introduction

The Distributed File Storage System is a Python-based application that provides a reliable and scalable way to store, manage, search, and retrieve files across multiple storage nodes.

Unlike traditional storage systems that depend on a single server, our system distributes file data across multiple nodes and maintains redundant copies to improve data availability and reliability.

The system also provides a web-based interface that allows users to interact with the storage environment easily, upload and download files, search for stored data, and monitor the status of storage nodes.

One of the main goals of this project is to minimize service interruptions and reduce the risk of data loss through distributed storage, file replication, and automatic failure detection.

⸻

2. The Problem

Traditional centralized file storage systems face several challenges that can affect their reliability and performance.

Problems with Traditional Storage Systems

1. Single Point of Failure

When all files depend on one central storage server, a server failure can make the entire storage system unavailable.

2. Data Loss Risk

Storing files in only one location increases the possibility of permanent data loss if the storage device or server fails.

3. Limited Scalability

Increasing storage capacity often requires upgrading the existing server instead of distributing the workload across multiple machines.

4. Service Unavailability

Hardware failures, network problems, or server downtime can prevent users from accessing their stored files.

5. Performance Bottlenecks

A single server may become overloaded when multiple users perform file operations simultaneously.

6. Lack of Automatic Failure Recovery

Without node monitoring and replication mechanisms, detecting failures and restoring data availability may require manual intervention.

⸻

3. Our Solution

To address these challenges, we developed a distributed file storage system that uses multiple storage nodes to manage and store file data.

Instead of relying on a single storage location, our system distributes files into smaller chunks and maintains multiple copies across available storage nodes.

The system also continuously monitors storage nodes through heartbeat messages. When a node becomes unavailable, the system detects the failure and attempts to replicate its stored chunks to another available node.

Through these mechanisms, our project aims to provide:

* Better file availability.
* Improved data reliability.
* Reduced dependency on a single server.
* Automatic node failure detection.
* Better storage scalability.
* More reliable file management.

⸻

4. Key Features

Distributed File Storage

Files are divided into smaller chunks of approximately 1 MB and distributed across multiple storage nodes.

File Replication

The system maintains two copies of each file chunk to improve data redundancy and availability.

Heartbeat Monitoring

Storage nodes periodically send heartbeat messages every 3 seconds to report their availability.

Automatic Failure Detection

The metadata server considers a node offline if it does not receive a heartbeat for more than 10 seconds.

Failure Recovery & Replication

When a node failure is detected, the web service attempts to copy the affected chunks to another available storage node.

Web-Based Dashboard

Users can access a web interface to manage files and monitor the storage environment.

File Management

The system supports:

* File Upload
* File Download
* File Search
* File Deletion

Node Monitoring

Users can view storage nodes, their availability, usage, and heartbeat status.

⸻

5. How the System Works

The system follows a distributed storage workflow:

1. The user uploads a file through the web interface or command-line client.
2. The web service receives the file and processes the storage request.
3. The file is divided into chunks of approximately 1 MB.
4. The chunks are distributed across available storage nodes.
5. Two copies of each chunk are maintained for redundancy.
6. File metadata and chunk locations are stored in an SQLite database.
7. Storage nodes send heartbeat messages every 3 seconds.
8. The metadata server monitors the availability of all registered nodes.
9. If a node stops sending heartbeats for more than 10 seconds, it is marked as offline.
10. The system attempts to replicate the affected chunks to another available node.

⸻

6. System Architecture

The system consists of three main components: a Web Service, a Metadata Server, and multiple Storage Nodes.

Architecture Diagram

             Browser / Command-Line Client
                         |
                        REST
                         |
                  Web Service
                   Port 5000
                         |
                  Metadata Server
                   Port 5001
                      SQLite
                         |
              Registration & Heartbeat
                         |
          +--------------+--------------+
          |              |              |
          v              v              v
      Storage Node 1  Storage Node 2  Storage Node 3
          |              |              |
          +--------------+--------------+
                 Distributed Storage

Main Components

Web Service (web.py)

* Provides the web interface.
* Handles file upload and download.
* Supports searching and deleting files.
* Communicates with the metadata server.

Metadata Server (metadata_server.py)

* Manages file metadata.
* Tracks storage node information.
* Receives registration and heartbeat messages.
* Monitors node availability.

Storage Nodes (storage_node.py)

* Store distributed file chunks.
* Maintain replicated data.
* Send periodic heartbeat messages.

Command-Line Client (client.py)

* Allows users to interact with the system through terminal commands.
* Supports upload, download, search, and delete operations.

⸻

7. Technologies Used

Technology	Purpose
Python 3.9+	Core application development
Socket Programming	Distributed component communication
REST API	Communication with the web service
SQLite	Metadata management
Docker	Containerization
Docker Compose	Managing multiple containers
Git & GitHub	Version control and collaboration

⸻

8. Web Interface

The system provides a web-based dashboard that makes interacting with the distributed storage environment easier.

Users can:

* Upload new files.
* Download stored files.
* Search for files by name.
* Delete files.
* View registered storage nodes.
* Monitor node availability and storage usage.
* View overall system statistics.

Web Application: http://127.0.0.1:5000

Dashboard: http://127.0.0.1:5000/dashboard

⸻

9. API Endpoints

Method	Endpoint	Description
GET	/files?q=text	List and search files
GET	/files/<name>	Retrieve file metadata and chunk locations
POST	/upload	Upload a file
GET	/download/<name>	Download a file
DELETE	/files/<name>	Delete a file
GET	/nodes	Retrieve storage node information
GET	/dashboard	View system statistics

⸻

10. Installation & Running

Requirements

* Python 3.9+
* Docker Desktop
* Docker Compose

Run Locally

Install dependencies:

pip install -r requirements.txt

Start the application:

python run.py

Open your browser:

http://127.0.0.1:5000

Run with Docker

Build and start all containers:

docker compose up --build

Stop the system:

docker compose down

Remove containers and associated volumes:

docker compose down -v

Simulate Node Failure

To simulate a storage node failure:

docker compose stop storage-node-1

The system can then be observed to verify its failure detection and recovery behavior.

Command-Line Operations

python src/distributed/client.py upload <path>
python src/distributed/client.py download <name>
python src/distributed/client.py search <name>
python src/distributed/client.py delete <name>

Run Tests

Stop the application first, then execute:

python tests/test_system.py

⸻

11. Repository Structure

scx61-foxes-distributed-file-storage/
│
├── benchmarks/
├── data/
├── docs/
│
├── src/
│   ├── serial/
│   └── distributed/
│       ├── metadata_server.py
│       ├── storage_node.py
│       ├── web.py
│       ├── client.py
│       └── static/
│           └── index.html
│
├── tests/
│   └── test_system.py
│
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── CONTRIBUTIONS.md
├── run.py
├── run.sh
└── README.md

⸻

12. Current Limitations

* No Authentication: User authentication and access control are not currently implemented.
* Offline Node Data: Chunks deleted while their storage node is offline may remain on that node’s disk.
* Network Dependency: Distributed operations depend on communication between storage nodes and system services.

⸻

13. Future Improvements

We aim to improve the system further through:

* User authentication and access control.
* Advanced replication and recovery strategies.
* Improved load balancing between storage nodes.
* Enhanced monitoring and reporting.
* Better scalability and performance.
* Improved web dashboard and user experience.

⸻

14. Team Information

Team Name: Foxes

Course: SCx61 – Distributed Systems

Team Members

* Mohamed ElSayed Sanad (Team Leader)
* Mohamed Khadr
* Mohamed Ashraf Othman
* Mohamed Ahmed Elsayed Megahed
* Mohamed Ashraf Ibrahim Anwar

⸻

License

This project is developed for the SCx61 Distributed Systems course.

© 2026 Team Foxes

⸻

<p align="center">
  **Distributed File Storage System**
  <br>
  Built with Python, Docker, and Distributed Systems Concepts.
  <br><br>
  **Team Foxes**
</p>
