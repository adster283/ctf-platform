FROM kalilinux/kali-rolling

ENV DEBIAN_FRONTEND=noninteractive

# Since this image should be relatively small we have opted to install select kali metapackages
# Find more here: https://www.kali.org/docs/general-use/metapackages/
RUN apt update && apt upgrade -y && apt install -y \
    xfce4 xfce4-goodies tightvncserver novnc websockify \
    firefox-esr curl net-tools \
    dbus-x11 wget

RUN apt install -y kali-linux-core kali-tools-crypto-stego kali-tools-fuzzing kali-linux-labs \
    kali-tools-information-gathering kali-tools-vulnerability kali-tools-web \
    kali-tools-database kali-tools-exploitation kali-tools-social-engineering

RUN apt install -y kali-tools-sniffing-spoofing kali-tools-post-exploitation kali-tools-forensics \
    kali-tools-reporting

RUN apt clean \
 && git clone --depth 1 https://github.com/danielmiessler/SecLists.git /wordlists/SecLists \
 && rm -rf /var/lib/apt/lists/*

COPY start-vnc.sh /start-vnc.sh
RUN chmod +x /start-vnc.sh

EXPOSE 6901

CMD ["/start-vnc.sh"]
