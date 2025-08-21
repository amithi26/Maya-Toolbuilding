from maya import cmds
import os
import json
import pprint

USERAPPDIR = cmds.internalVar(userAppDir=True)

#  use os-specific seperator (ex: / on mac, \ on windows) to join the directory names together
DIRECTORY = os.path.join(USERAPPDIR, 'controllerLibrary')

def createDirectory(directory=DIRECTORY):
    """
    Creates a directory if it does not exist.

    Args:
        directory (str): directory to create 
    """
    if not os.path.exists(directory):
        os.mkdir(directory)


class ControllerLibrary(dict):

    def save(self, name, directory=DIRECTORY, screenshot=True, **info):
        createDirectory(directory)

        path = os.path.join(directory, '%s.ma' % name)
        infoFile = os.path.join(directory, '%s.json' % name)

        info['name'] = name
        info['path'] = path

        cmds.file(rename=path)
        # if file exists force to save over it
        if cmds.ls(selection=True):
            cmds.file(force=True, type='mayaAscii', exportSelected=True)
        else: 
            cmds.file(save=True, type='mayaAscii', force=True)

        if screenshot:
            info['screenshot'] = self.saveScreenshot(name, directory)

        # with an open file infofile, open in write mode, store this file in temp variable f
        # use json to dump the info dictionary into the file f
        # called python context
        with open(infoFile, 'w') as f:
            json.dump(info, f, indent=4)
        
        self[name] = info

    
    def find(self, directory=DIRECTORY):
        self.clear()
        if not os.path.exists(directory):
            return
        
        files = os.listdir(directory)
        mayaFiles = [f for f in files if f.endswith('.ma') or f.endswith('.mb')]
        
        for ma in mayaFiles:
            name, ext = os.path.splitext(ma) 
            path = os.path.join(directory, ma)

            infoFile = '%s.json' % name
            if infoFile in files:
                infoFile = os.path.join(directory, infoFile)
                with open(infoFile, 'r') as f:
                    info = json.load(f)
                pprint.pprint(info)
            else:
                info = {}
            
            screenshot = '%s.jpg' % name
            if screenshot in files:
                info[screenshot] = os.path.join(directory, name)
            
            info['name'] = name
            info['path'] = path

            self[name] = info

        # pretty print the dictionary
        #pprint.pprint(self)

    def load(self, name):
        path = self[name]['path']
        cmds.file(path, i=True, usingNamespaces=False)
    
    def saveScreenshot(self, name, directory=DIRECTORY):
        path = os.path.join(directory, '%s.jpg' % name)

        # create a screenshot of the current scene
        cmds.viewFit()
        # set the current camera to perspective. 
        # 8 is the default image format for Maya, jpeg
        cmds.setAttr('defaultRenderGlobals.imageFormat', 8)

        cmds.playblast(completeFilename=path, forceOverwrite=True, format='image', width=200, height=200, 
                       showOrnaments=False, startTime=1, endTime=1, viewer=False)

        return path