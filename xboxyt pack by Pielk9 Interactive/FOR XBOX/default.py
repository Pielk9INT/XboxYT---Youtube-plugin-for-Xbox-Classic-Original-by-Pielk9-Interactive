# -*- coding: utf-8 -*-
import sys
import urllib
import urllib2
import socket
import re
import xbmc
import xbmcgui
import xbmcplugin

PC_IP = 'YOUR IP' 
PC_PORT = '8080'

BASE_URL = 'http://' + PC_IP + ':' + PC_PORT
HANDLE = int(sys.argv[1])

def json_simple_decode(json_str):
    pattern = re.compile(r'\{"title":\s*"(.*?)",\s*"id":\s*"(.*?)",\s*"duration":\s*(\d+|null)\}')
    matches = pattern.findall(json_str)
    results = []
    for match in matches:
        results.append({
            'title': match[0].decode('utf-8', 'ignore'),
            'id': match[1],
            'duration': match[2]
        })
    return results

def main_menu():
    li = xbmcgui.ListItem('Search in YouTube')
    url = sys.argv[0] + '?mode=search'
    xbmcplugin.addDirectoryItem(handle=HANDLE, url=url, listitem=li, isFolder=True)
    xbmcplugin.endOfDirectory(HANDLE)

def search_youtube():
    kb = xbmc.Keyboard('', 'set title:')
    kb.doModal()
    if kb.isConfirmed():
        query = kb.getText()
        if query:
            encoded_query = urllib.quote_plus(query)
            search_url = BASE_URL + '/search?q=' + encoded_query
            
            try:
                response = urllib2.urlopen(search_url, timeout=15)
                json_data = response.read()
                videos = json_simple_decode(json_data)
                
                if not videos:
                    xbmcgui.Dialog().ok("Xbox YT", "No videos or server err.")
                    return
                
                for video in list(videos):
                    title = video['title'].encode('utf-8', 'ignore')
                    v_id = video['id']
                    
                    li = xbmcgui.ListItem(title)
                    stream_url = BASE_URL + '/stream?id=' + v_id
                    
                    xbmcplugin.addDirectoryItem(handle=HANDLE, url=stream_url, listitem=li, isFolder=False)
                    
                xbmcplugin.endOfDirectory(HANDLE)
                
            except Exception, e:
                xbmcgui.Dialog().ok("Blad", "Can't connect to PC server: " + str(e))

if len(sys.argv) < 2:
    sys.exit()

params = sys.argv[2] if len(sys.argv) > 2 else ''

if not params:
    main_menu()
else:
    if '?mode=search' in params:
        search_youtube()