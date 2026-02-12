## Voice Assistant Project

Since docker container cannot access microphone or speaker. The docker version only takes recorded voice inputs, prints the response for that recording and terminates. While running mention the voice sample input.

Running locally allows the microphone and speaker access. It will then run like a normal chatbot. 
Wher user can have continuous conversation with the bot and it only terminates when user says STOP/EXIT.

### Build Docker Image
docker build -t assistant .

### Run Container
docker run --rm assistant python main_hybrid.py samples/[file_name].mp4

### Run Locally with file inputs
python main_hybrid.py samples/[file_name].mp4

### Run Locally with Microphone
python main.py

### Updating on Git
git add .
git commit -m "your message"
git push


### Supported Commands
- What is the weather on Monday in Berlin?
- Schedule an appointment
- List all events
- Delete previous event
- Delete event [number]
- Stop/Exit
- change location of event 3

