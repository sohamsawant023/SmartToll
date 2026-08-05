<div align="center">
  <br><br><br>
  <h1>Phoenix Computers Training Institute</h1>
  <br>
  <h2>Course</h2>
  <h3>Artificial Intelligence & Machine Learning</h3>
  <br>
  <p>A</p>
  <p>Project Report</p>
  <p>on</p>
  <br>
  <h2>Intelligent Toll Management & Automation System using AI</h2>
  <br><br>
  <p>Submitted by</p>
  <h3>Soham</h3>
  <br>
  <p>guidance of</p>
  <h3>Malhar Dhavale</h3>
  <br><br><br><br><br><br><br><br>
  <hr style="border-top: 3px solid #8b4513;">
  <div style="display: flex; justify-content: space-between;">
    <span>Phoenix Computers</span>
    <span>1</span>
  </div>
</div>

<div style="page-break-after: always;"></div>

<div align="center">
  <br><br>
  <h1>CERTIFICATE</h1>
  <br><br>
</div>
<div style="text-align: justify; line-height: 1.6;">
  <p>This is to certify that,</p>
  <p align="center"><strong>Mr. Soham</strong></p>
  <p>has successfully completed the Artificial Intelligence & Machine Learning project entitled <strong>"Intelligent Toll Management & Automation System using AI"</strong> under the guidance and supervision of <strong>Mr. Malhar Dhavale</strong> at <strong>Phoenix Computers Training Institute</strong> during the academic year <strong>2026–2027</strong>.</p>
  
  <p>This project was carried out as part of practical training in Artificial Intelligence and Machine Learning. It focuses on developing an intelligent, production-ready toll automation platform using YOLO-based object detection, Automatic Number Plate Recognition (ANPR), and Fastag simulation. The work completed by the student has been found to be satisfactory and reflects a good understanding of computer vision, real-time data streaming, and the practical application of AI in smart city infrastructure.</p>
  
  <br><br><br><br>
  <p><strong>Mr. Malhar Dhavale</strong><br>
  Project Guide,<br>
  Phoenix Computers Training Institute</p>
</div>
<br><br><br><br><br><br><br><br>
<hr style="border-top: 3px solid #8b4513;">
<div style="display: flex; justify-content: space-between;">
  <span>Phoenix Computers</span>
  <span>2</span>
</div>

<div style="page-break-after: always;"></div>

<div align="center">
  <br><br>
  <h1>ACKNOWLEDGEMENT</h1>
  <br><br>
</div>
<div style="text-align: justify; line-height: 1.6;">
  <p>We take this opportunity to express our sincere gratitude to our guide, <strong>Mr. Malhar Dhavale</strong>, for his constant guidance, valuable suggestions, and unwavering support throughout the development of our project, <strong>"Intelligent Toll Management & Automation System using AI."</strong> His encouragement and technical insights played an important role in helping us complete this project successfully.</p>

  <p>We are also thankful to <strong>Phoenix Computers Training Institute</strong> for providing us with the opportunity, resources, and learning environment that enabled us to enhance our knowledge and gain practical experience in Artificial Intelligence and Machine Learning.</p>

  <p>We would like to express our heartfelt gratitude to our parents, friends, and well-wishers for their continuous encouragement, motivation, and support throughout this journey. Their confidence in us kept us motivated during every stage of the project.</p>

  <p>Finally, we extend our sincere thanks to everyone who contributed directly or indirectly to the successful completion of this project. Their support and encouragement have been truly valuable, and we are grateful for their contribution.</p>
</div>
<br><br><br><br><br><br><br><br>
<hr style="border-top: 3px solid #8b4513;">
<div style="display: flex; justify-content: space-between;">
  <span>Phoenix Computers</span>
  <span>3</span>
</div>

<div style="page-break-after: always;"></div>

<div align="center">
  <br><br>
  <h1>ABSTRACT</h1>
  <br><br>
</div>
<div style="text-align: justify; line-height: 1.6;">
  <p>Manual toll collection systems are prone to severe traffic congestion, revenue leakage, and high operational costs. With the increasing volume of vehicles on modern highways, there is a pressing need for automated, intelligent systems that can process vehicles seamlessly without requiring them to stop. The shift towards smart city infrastructure demands highly accurate, real-time vehicle classification and toll deduction mechanisms.</p>
  
  <p><strong>Intelligent Toll Management & Automation System using AI (SmartToll AI)</strong> is a production-grade Artificial Intelligence solution developed to automate highway toll collection. The system utilizes a fine-tuned Convolutional Neural Network (YOLOv11n) for real-time vehicle detection, tracking, and classification into six distinct categories: Car, Motorcycle, Bus, Truck, LCV, and Van. Coupled with an Automatic Number Plate Recognition (ANPR) engine and a ByteTrack persistence module, the system captures the vehicle's license plate and deducts the appropriate toll amount using a simulated Fastag wallet system.</p>
  
  <p>The project follows a complete full-stack AI workflow. The backend is powered by FastAPI, featuring non-blocking asynchronous OCR pipelines and WebSocket integrations that stream live metrics to a React-based frontend dashboard. Performance is optimized using hardware acceleration (CUDA), spatial heuristics to differentiate vehicle sub-classes, and image enhancement techniques (CLAHE) to guarantee high accuracy even in varying lighting conditions.</p>
  
  <p>Rather than simply identifying vehicles, the proposed system provides an end-to-end operational platform. It prevents duplicate toll deductions, flags anomalies and emergency vehicles, and provides administrators with a comprehensive dashboard to monitor live revenue, traffic density, and system health. This makes it a practical, highly scalable solution for modernizing transportation infrastructure.</p>
</div>
<br><br><br><br><br><br><br><br>
<hr style="border-top: 3px solid #8b4513;">
<div style="display: flex; justify-content: space-between;">
  <span>Phoenix Computers</span>
  <span>4</span>
</div>

<div style="page-break-after: always;"></div>

<div align="center">
  <br><br>
  <h1>INDEX</h1>
  <br><br>
  <table border="1" cellpadding="10" cellspacing="0" width="80%">
    <tr>
      <th>Sr. No</th>
      <th>CONTENT</th>
    </tr>
    <tr><td align="center">1</td><td>Introduction</td></tr>
    <tr><td align="center">2</td><td>Problem Statement & Objectives</td></tr>
    <tr><td align="center">3</td><td>Scope & Existing System</td></tr>
    <tr><td align="center">4</td><td>Proposed System & Architecture</td></tr>
    <tr><td align="center">5</td><td>Software & Hardware Requirements</td></tr>
    <tr><td align="center">6</td><td>Dataset Description</td></tr>
    <tr><td align="center">7</td><td>Machine Learning Algorithms</td></tr>
    <tr><td align="center">8</td><td>Project Workflow</td></tr>
    <tr><td align="center">9</td><td>Module Description & Database Design</td></tr>
    <tr><td align="center">10</td><td>Results and Discussion</td></tr>
    <tr><td align="center">11</td><td>Advantages & Limitations</td></tr>
    <tr><td align="center">12</td><td>Conclusion & Future Scope</td></tr>
    <tr><td align="center">13</td><td>References</td></tr>
  </table>
</div>
<br><br><br><br><br><br><br><br>
<hr style="border-top: 3px solid #8b4513;">
<div style="display: flex; justify-content: space-between;">
  <span>Phoenix Computers</span>
  <span>5</span>
</div>

<div style="page-break-after: always;"></div>

<div align="center">
  <br><br>
  <h1>INTRODUCTION</h1>
  <br><br>
</div>
<div style="text-align: justify; line-height: 1.6;">
  <p>Highway toll collection is a critical revenue generation mechanism for maintaining and expanding road infrastructure. However, traditional manual toll booths cause significant bottlenecks, leading to long queues, increased carbon emissions, and driver frustration. While RFID-based solutions like Fastag have improved throughput, they still suffer from hardware failures, tag misreads, and lane indiscipline. </p>
  
  <p>With the rapid advancement of Artificial Intelligence and Computer Vision, automated screening systems have the potential to fully replace or augment physical toll barriers. By analyzing live camera feeds, AI can instantly classify a vehicle's type and read its license plate, enabling seamless, barrier-free tolling.</p>
  
  <p>This project, <strong>"Intelligent Toll Management & Automation System using AI,"</strong> uses Deep Learning (YOLO object detection) and Optical Character Recognition (OCR) to analyze live video streams. The system classifies vehicles into authorized categories (Car, Bus, Truck, LCV, Van, Motorcycle) while actively filtering out pedestrians and animals. The predicted vehicle class determines the toll pricing, and the recognized number plate is used to securely deduct the amount from a simulated Fastag wallet.</p>
  
  <p>The project follows a structured full-stack workflow. It includes a high-performance FastAPI backend capable of processing 30-60 frames per second, a SQLite database operating in Write-Ahead Logging (WAL) mode for real-time transaction recording, and a dynamic React frontend featuring glassmorphism design. By combining AI-driven vehicle classification with live financial transactions and anomaly detection, the system aims to improve highway efficiency, prevent toll fraud, and support the next generation of smart transportation.</p>
</div>
<br><br><br><br><br><br><br><br>
<hr style="border-top: 3px solid #8b4513;">
<div style="display: flex; justify-content: space-between;">
  <span>Phoenix Computers</span>
  <span>6</span>
</div>

<div style="page-break-after: always;"></div>

<div align="center">
  <br><br>
  <h1>PROBLEM STATEMENT & OBJECTIVES</h1>
  <br><br>
</div>
<div style="text-align: justify; line-height: 1.6;">
  <h2>Problem Statement</h2>
  <p>Current electronic toll collection systems rely heavily on physical RFID tags. When tags are damaged, missing, or improperly scanned, vehicles are forced to stop, requiring manual intervention which disrupts the flow of traffic. Furthermore, existing systems struggle to independently verify if the vehicle class registered to the RFID tag matches the actual vehicle passing through (e.g., a truck using a car's tag to pay a lower toll), resulting in substantial revenue leakage.</p>

  <h2>Objectives</h2>
  <ul>
    <li>To develop a real-time computer vision system capable of classifying vehicles into precise categories (Car, Bus, Truck, LCV, Van, Motorcycle) with over 95% accuracy.</li>
    <li>To implement a robust Automatic Number Plate Recognition (ANPR) pipeline tailored for Indian license plate formats to serve as a primary or fallback identification method.</li>
    <li>To integrate an automated toll deduction engine that queries a simulated Fastag database and prevents duplicate charges within a 5-minute window.</li>
    <li>To build a live web dashboard that visualizes traffic density, revenue metrics, and system health using WebSockets.</li>
    <li>To optimize the AI inference pipeline to ensure non-blocking, asynchronous execution capable of sustaining 30-60 FPS on standard GPU hardware.</li>
  </ul>
</div>
<br><br><br><br><br><br><br><br>
<hr style="border-top: 3px solid #8b4513;">
<div style="display: flex; justify-content: space-between;">
  <span>Phoenix Computers</span>
  <span>7</span>
</div>

<div style="page-break-after: always;"></div>

<div align="center">
  <br><br>
  <h1>DATASET DESCRIPTION</h1>
  <br><br>
</div>
<div style="text-align: justify; line-height: 1.6;">
  <p>The primary data used to fine-tune and test this project consists of Indian highway vehicle datasets and synthesized Fastag transaction records. A custom subset of COCO, specifically constrained to motorized vehicles, was utilized for the YOLO object detection model.</p>

  <h2>Dataset Features</h2>
  <table border="1" cellpadding="10" cellspacing="0" width="100%">
    <tr>
      <th>Feature</th>
      <th>Description</th>
    </tr>
    <tr>
      <td>Live Camera / Video Stream</td>
      <td>Input RTSP or MP4 video feed simulating the toll plaza camera.</td>
    </tr>
    <tr>
      <td>Vehicle Class</td>
      <td>The predicted category of the vehicle (Target Variable for YOLO/CNN).</td>
    </tr>
    <tr>
      <td>License Plate Image</td>
      <td>The dynamically cropped Region of Interest (ROI) passed to the OCR engine.</td>
    </tr>
    <tr>
      <td>Fastag ID</td>
      <td>Unique identifier linking a vehicle's license plate to a digital wallet.</td>
    </tr>
    <tr>
      <td>Toll Amount</td>
      <td>Dynamically calculated currency value based on the Vehicle Class.</td>
    </tr>
    <tr>
      <td>Transaction Status</td>
      <td>Success, Low Balance, or Blacklisted (Target Variable for Toll Logic).</td>
    </tr>
  </table>
</div>
<br><br><br><br><br><br><br><br>
<hr style="border-top: 3px solid #8b4513;">
<div style="display: flex; justify-content: space-between;">
  <span>Phoenix Computers</span>
  <span>8</span>
</div>

<div style="page-break-after: always;"></div>

<div align="center">
  <br><br>
  <h1>SOFTWARE & HARDWARE REQUIREMENTS</h1>
  <br><br>
</div>
<div style="text-align: justify; line-height: 1.6;">
  <h2>Software:</h2>
  <ul>
    <li><strong>Python 3.12+</strong> (Backend processing and AI inference)</li>
    <li><strong>Node.js & npm</strong> (Frontend environment)</li>
    <li><strong>FastAPI</strong> (High-performance backend framework)</li>
    <li><strong>React & Vite</strong> (Frontend UI library and bundler)</li>
    <li><strong>SQLite</strong> (Lightweight, WAL-enabled database)</li>
  </ul>

  <h2>Python Libraries:</h2>
  <p><strong>Ultralytics (YOLO)</strong><br>
  Used to build, run, and evaluate the Convolutional Neural Network (CNN) for real-time object detection and ByteTrack persistence.</p>
  
  <p><strong>OpenCV</strong><br>
  Used for video stream handling, CLAHE image enhancement, denoising, and bounding-box rendering.</p>
  
  <p><strong>EasyOCR / PaddleOCR</strong><br>
  Used to perform Optical Character Recognition on cropped vehicle license plates.</p>
  
  <p><strong>WebSockets</strong><br>
  Used for pushing live traffic metrics and Fastag transaction statuses from the server to the browser.</p>
</div>
<br><br><br><br><br><br><br><br>
<hr style="border-top: 3px solid #8b4513;">
<div style="display: flex; justify-content: space-between;">
  <span>Phoenix Computers</span>
  <span>9</span>
</div>

<div style="page-break-after: always;"></div>

<div align="center">
  <br><br>
  <h1>MACHINE LEARNING ALGORITHMS</h1>
  <br><br>
</div>
<div style="text-align: justify; line-height: 1.6;">
  <p>Machine Learning and Deep Learning algorithms are used to analyze video frames, predict vehicle classes, and extract alphanumeric text. In this project, specialized algorithms are pipelined together to achieve accurate, real-time tolling.</p>

  <h2>1. Convolutional Neural Network (YOLOv11n)</h2>
  <p>YOLO (You Only Look Once) is a state-of-the-art, real-time object detection system. In this project, a nano-variant is used to analyze the camera feed and classify vehicles into targeted classes. It applies non-maximum suppression and ByteTrack to assign unique, persistent IDs to vehicles as they move across frames.</p>
  <strong>Advantages:</strong>
  <ul>
    <li>Extremely fast inference, suitable for 60 FPS video streams.</li>
    <li>Automatically extracts complex spatial features to differentiate similar vehicles.</li>
  </ul>

  <h2>2. Spatial & Color Heuristics (Decision Trees / Rule-Based)</h2>
  <p>To overcome the limitations of standard COCO classes, mathematical heuristics are applied to YOLO's bounding boxes. Aspect ratio calculations differentiate Cars from Vans and Trucks from Light Commercial Vehicles (LCV).</p>
  <strong>Advantages:</strong>
  <ul>
    <li>Zero additional computational cost.</li>
    <li>Highly interpretable and easy to tune.</li>
  </ul>

  <h2>3. Optical Character Recognition (CRNN)</h2>
  <p>A Convolutional Recurrent Neural Network (EasyOCR) is used for the ANPR subsystem. It reads the alphanumeric characters from the cropped license plate images and maps them to standard text.</p>

  <h2>Algorithm Comparison:</h2>
  <table border="1" cellpadding="10" cellspacing="0" width="100%">
    <tr>
      <th>Algorithm</th>
      <th>Purpose</th>
      <th>Advantages</th>
    </tr>
    <tr>
      <td>YOLOv11n (CNN)</td>
      <td>Vehicle Detection & Classification</td>
      <td>High accuracy and real-time inference speed.</td>
    </tr>
    <tr>
      <td>ByteTrack</td>
      <td>Vehicle ID Persistence</td>
      <td>Prevents duplicate counting of the same vehicle.</td>
    </tr>
    <tr>
      <td>EasyOCR (CRNN)</td>
      <td>License Plate Reading</td>
      <td>Effective for reading text from noisy, real-world images.</td>
    </tr>
  </table>
</div>
<br><br><br><br><br><br><br><br>
<hr style="border-top: 3px solid #8b4513;">
<div style="display: flex; justify-content: space-between;">
  <span>Phoenix Computers</span>
  <span>10</span>
</div>

<div style="page-break-after: always;"></div>

<div align="center">
  <br><br>
  <h1>SYSTEM ARCHITECTURE & WORKFLOW</h1>
  <br><br>
</div>
<div style="text-align: justify; line-height: 1.6;">
  <h2>System Architecture</h2>
  <p>The architecture follows an asynchronous, event-driven model to ensure the heavy AI workloads do not block the video stream. The system is divided into the Vision Node (Camera, YOLO, Tracking), the Analytics Node (OCR, Fastag DB, Fraud Detection), and the Presentation Node (React Dashboard).</p>

  <h2>Project Workflow</h2>
  
  <p><strong>Step 1: Frame Acquisition & Preprocessing</strong><br>
  Frames are captured from the RTSP stream. A CLAHE filter and Fast Non-Local Means Denoising are applied to enhance contrast and remove grain, ensuring the image is a valid 3-channel BGR matrix.</p>

  <p><strong>Step 2: Detection & Tracking</strong><br>
  The enhanced frame is passed to YOLO. Vehicles are detected with a strict confidence threshold of 0.70. ByteTrack assigns a persistent ID to each vehicle.</p>

  <p><strong>Step 3: Asynchronous ANPR</strong><br>
  Upon detecting a valid vehicle, its bounding box is cropped and dispatched to a background thread. The OCR engine reads the plate, validates it against Indian State formats, and applies typo-correction (e.g., '0' to 'O').</p>

  <p><strong>Step 4: Toll Deduction & Database Logging</strong><br>
  The system queries the Fastag database using the recognized plate. If the vehicle hasn't been charged in the last 5 minutes, the toll amount is deducted. The transaction is logged into the SQLite WAL database.</p>

  <p><strong>Step 5: Live Dashboard Update</strong><br>
  A FastAPI WebSocket manager instantly broadcasts the updated transaction, revenue metrics, and system FPS to the React frontend, which renders the data using Recharts and Framer Motion animations.</p>
</div>
<br><br><br><br><br><br><br><br>
<hr style="border-top: 3px solid #8b4513;">
<div style="display: flex; justify-content: space-between;">
  <span>Phoenix Computers</span>
  <span>11</span>
</div>

<div style="page-break-after: always;"></div>

<div align="center">
  <br><br>
  <h1>RESULTS AND CONCLUSION</h1>
  <br><br>
</div>
<div style="text-align: justify; line-height: 1.6;">
  <h2>Results</h2>
  <p>The deployed SmartToll AI system successfully processes video feeds at 30-60 frames per second on standard GPU hardware. The strict 0.70 confidence threshold and custom aspect-ratio heuristics effectively eliminated false positive pedestrian detections while accurately differentiating between similar vehicles like Cars and Vans. The asynchronous ANPR pipeline ensured that OCR text extraction did not cause the video stream to freeze, and the WebSocket integration provided sub-second latency for dashboard updates.</p>

  <h2>Advantages</h2>
  <ul>
    <li><strong>Barrier-Free Tolling:</strong> Eliminates physical queues and reduces travel time.</li>
    <li><strong>Fraud Prevention:</strong> Cross-verifies the physical vehicle class with the Fastag account to prevent class-mismatch fraud.</li>
    <li><strong>High Performance:</strong> Asynchronous background threading prevents AI bottlenecks.</li>
    <li><strong>Modern UI:</strong> A professional, dark-themed glassmorphism interface provides clear insights to administrators.</li>
  </ul>

  <h2>Limitations</h2>
  <ul>
    <li>OCR accuracy can degrade heavily during extreme weather conditions (heavy rain/fog) if the camera lacks IR capabilities.</li>
    <li>Heuristic-based sub-classification relies on standard camera angles; extreme top-down views may skew aspect ratios.</li>
  </ul>

  <h2>Future Scope</h2>
  <ul>
    <li>Integration with government VAHAN databases for real-time stolen vehicle alerts.</li>
    <li>Deploying specialized Edge AI devices (NVIDIA Jetson) directly at the toll plazas for decentralized processing.</li>
    <li>Training a custom YOLO model strictly on Indian toll plaza data to replace rule-based aspect ratio heuristics entirely.</li>
  </ul>

  <h2>Conclusion</h2>
  <p>The <strong>Intelligent Toll Management & Automation System using AI</strong> presents a highly scalable, AI-assisted approach to highway infrastructure. By combining Deep Learning object detection with asynchronous OCR and real-time web technologies, the application not only identifies and bills vehicles automatically but also provides a transparent, data-rich management portal. Overall, the project demonstrates how Artificial Intelligence can fundamentally modernize transportation systems, reducing congestion and preventing revenue loss.</p>
</div>
<br><br><br><br><br><br><br><br>
<hr style="border-top: 3px solid #8b4513;">
<div style="display: flex; justify-content: space-between;">
  <span>Phoenix Computers</span>
  <span>12</span>
</div>

<div style="page-break-after: always;"></div>

<div align="center">
  <br><br>
  <h1>REFERENCES</h1>
  <br><br>
</div>
<div style="text-align: justify; line-height: 1.6;">
  <ol>
    <li>Ultralytics YOLO Documentation – https://docs.ultralytics.com</li>
    <li>OpenCV Documentation – https://opencv.org</li>
    <li>FastAPI Documentation – https://fastapi.tiangolo.com</li>
    <li>React & Vite Documentation – https://react.dev</li>
    <li>EasyOCR GitHub Repository – https://github.com/JaidedAI/EasyOCR</li>
    <li>Aurélien Géron, <em>Hands-On Machine Learning with Scikit-Learn, Keras & TensorFlow</em>, O'Reilly Media.</li>
    <li>Ian Goodfellow, Yoshua Bengio, and Aaron Courville, <em>Deep Learning</em>, MIT Press.</li>
  </ol>
</div>
<br><br><br><br><br><br><br><br>
<hr style="border-top: 3px solid #8b4513;">
<div style="display: flex; justify-content: space-between;">
  <span>Phoenix Computers</span>
  <span>13</span>
</div>
