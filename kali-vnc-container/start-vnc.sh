#!/bin/bash

# Set VNC password
mkdir -p ~/.vnc
echo "ctf123" | vncpasswd -f > ~/.vnc/passwd
chmod 600 ~/.vnc/passwd

# Start VNC server
export USER=root
vncserver :1 -geometry 1280x720 -depth 24

# Start noVNC
websockify --web=/usr/share/novnc/ --wrap-mode=ignore 6901 localhost:5901

echo "The startup stript ran"
