# Kali

## Purpose of this container

One of the core features of this platform is the inbuilt Kali browser-based machines that users can use to attack challenges. This feature makes the platform easy to use in a lab environment for users who are unable to install resource-intensive virtual machines on their devices.

When a user starts a challenge, the platform will spin up a Kali instance that is networked to their challenge instance, allowing them to have their own isolated network and skip the need for VPNs.

## Customising the container

We have based our Kali machine on a base Kali Docker image and added any required tools along with a NoVNC client enabling the in-browser functionality.

The Dockerfile is where most of the magic happens and is essentially just a bunch of apt install commands that install everything we need. In its current form, we are simply grabbing some of Kali's most popular tools and welcome any suggestions for better fine-tuning this selection.

We also have a start-vnc.sh script that runs on the container when it is started up. This script starts a VNC server and then a NoVNC server that forwards the VNC connection to a web-based client.

## Work in progress

Due to time constraints, we have not fully completed our configuration for this container, and some features we still need to add include:

- Randomly generated passwords
- Smaller image size by reducing packages installed
- Some packages currently require chown root:root even with root user
- Theming/ricing to make it look more modern
