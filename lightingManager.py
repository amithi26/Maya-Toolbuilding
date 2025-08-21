#
# With the Light Manager project completed, here are some ideas on how you can continue on to improve it:

# The solo button can be activated on multiple lights at once. This can cause confusion. 
# You can modify the onSolo method to make sure only one light can be solo'd at once.

# The UI looks a little drab. You can use the stylesheets to give the buttons some color to spice it up a bit.

# Exporting the JSON file only allows one file per day because of the naming of the file. 
# Change the naming so it can allow many files per day. This can be done by adding seconds to the name as well.

# Let the user choose where to save the lights file to.

#



import time
from Qt import QtWidgets, QtCore, QtGui
import pymel.core as pm
from functools import partial

import Qt
import logging
from maya import OpenMayaUI as omui
import json
import os

logging.basicConfig()
logger = logging.getLogger('LightingManager')
logger.setLevel(logging.INFO)

if Qt.__binding__ == "PySide":
    from shiboken import wrapInstance
    from Qt.QtCore import Signal
    logger.debug("Using PySide with shiboken")
elif Qt.__binding__.startswith('PyQt'):
    from sip import wrapinstance as wrapInstance
    from Qt.QtCore import pyqtSignal as Signal
    logger.debug("Using PyQt with sip")
else:
    from shiboken6 import wrapInstance
    from Qt.QtCore import Signal
    logger.debug("Using PySide6 with shiboken")


def getMayaMainWindow():
    win = omui.MQtUtil.mainWindow()
    ptr = wrapInstance(int(win), QtWidgets.QMainWindow)
    return ptr

def getDock(name="LightingManagerDock"):
    deleteDock(name)
    ctrl = pm.workspaceControl(name, dockToMainWindow=("right", 1), label="Lighting Manager")
    qtCtrl = omui.MQtUtil.findControl(ctrl)

    ptr = wrapInstance(int(qtCtrl), QtWidgets.QWidget)
    return ptr

def deleteDock(name="LightingManagerDock"):
    if pm.workspaceControl(name, query=True, exists=True):
        pm.deleteUI(name)


class LightManager(QtWidgets.QWidget):
    

    lightTypes = {
        "Point Light" : pm.pointLight,
        "Spot Light" : pm.spotLight,
        "Directional Light" : pm.directionalLight,
        # partial is used to create a partial function that calls pm.shadingNode with specific arguments
        # stores function name AND its arguments
        "Area Light" : partial(pm.shadingNode, 'areaLight', asLight=True),
        "Volume Light" : partial(pm.shadingNode, 'volumeLight', asLight=True),
    }

    def __init__(self, dock=True):
        if dock:
            parent = getDock()
        else:
            deleteDock()

            try:
                pm.deleteUI("lightingManager")
            except:
                logger.debug("No previous UI exists")

            parent = QtWidgets.QDialog(parent=getMayaMainWindow())
            parent.setObjectName('lightingManager')
            parent.setWindowTitle("Lighting Manager")
            layout = QtWidgets.QVBoxLayout(parent)

        super(LightManager, self).__init__(parent = parent)
        
        self.buildUI()
        self.populate()

        self.parent().layout().addWidget(self)
        if not dock:
            parent.show()

    
    def populate(self):
        # while self.scrollLayout can count its children
        # get the child at position 0 to get its LightWidget

        while self.scrollLayout.count():
            # takeAt(0) sets the parent of the widget to None
            widget = self.scrollLayout.takeAt(0).widget()
            if widget:
                widget.setVisible(False)
                widget.deleteLater()
            
        for light in pm.ls(type=["areaLight", "spotLight", "pointLight", "directionalLight", "volumeLight"]):
            self.addLight(light)


    def buildUI(self):
        # grid layout lets us place widgets based on x and y coordinates
        layout = QtWidgets.QGridLayout(self)

        self.lightTypeCB = QtWidgets.QComboBox()
        for lightType in sorted(self.lightTypes):
            self.lightTypeCB.addItem(lightType)
        layout.addWidget(self.lightTypeCB, 0, 0, 1, 2)

        createBtn = QtWidgets.QPushButton('Create')
        createBtn.clicked.connect(self.createLight)
        layout.addWidget(createBtn, 0, 2)

        scrollWidget = QtWidgets.QWidget()
        scrollWidget.setSizePolicy(QtWidgets.QSizePolicy.Maximum, QtWidgets.QSizePolicy.Maximum)
        self.scrollLayout = QtWidgets.QVBoxLayout(scrollWidget)

        scrollArea = QtWidgets.QScrollArea()
        scrollArea.setWidgetResizable(True)
        scrollArea.setWidget(scrollWidget)
        layout.addWidget(scrollArea, 1, 0, 1, 3)

        saveBtn = QtWidgets.QPushButton("Save")
        saveBtn.clicked.connect(self.saveLights)
        layout.addWidget(saveBtn, 2, 0)

        importBtn = QtWidgets.QPushButton('Import')
        importBtn.clicked.connect(self.importLights)
        layout.addWidget(importBtn, 2, 1)

        refreshBtn = QtWidgets.QPushButton('Refresh')
        refreshBtn.clicked.connect(self.populate)
        layout.addWidget(refreshBtn, 2, 2,)
        
    
    def saveLights(self):
        properties={}
        for lightWidget in self.findChildren(LightWidget):
            light = lightWidget.light
            transform = light.getTransform()

            properties[str(transform)] = {
                'translate' : list(transform.translate.get()),
                'rotation' : list(transform.rotate.get()),
                'lightType' : pm.objectType(light),
                'intensity' : light.intensity.get(),
                'color' : light.color.get()

            }
        
        directory = self.getDirectory()
        
        lightFile = os.path.join(directory, 'lightFile_%s.json' % time.strftime('%m%d'))
        with open(lightFile, 'w') as f:
            json.dump(properties, f, indent=4)

        logger.info('Saving file to %s' % lightFile)





    def getDirectory(self):
        directory = os.path.join(pm.internalVar(userAppDir=True), 'lightManager')
        if not os.path.exists(directory):
            os.mkdir(directory)
        return directory


    def importLights(self):
        directory = self.getDirectory()
        fileName = QtWidgets.QFileDialog.getOpenFileName(self, "Light Browser", directory)

        with open(fileName[0], 'r') as f:
            properties = json.load(f)
        
        for light, info in properties.items():
            lightType = info.get('lightType')
            for lt in self.lightTypes:
                if ("%sLight" % lt.split()[0].lower()) == lightType:
                    break
            else:
                logger.info("Cannot find a corresponding light type for %s (%s)" % (light, lightType))
                continue

            light = self.createLight(lightType=lt)
            light.intensity.set(info.get('intensity'))
            light.color.set(info.get('color'))

            transform = light.getTransform()
            transform.translate.set(info.get('translate'))
            transform.rotate.set(info.get('rotation'))

        self.populate()




    
    def createLight(self, lightType = None, add = True):
        if not lightType:
            lightType = self.lightTypeCB.currentText()

        # func holds a function, fetched from the key which is lightType
        func = self.lightTypes[lightType]

        light = func()
        if add:
            self.addLight(light)
        return light

    # this function adds a light widget to the scroll layout
    # it takes a light as an argument, which can be a PyNode or a string
    def addLight(self, light):
        widget = LightWidget(light)
        self.scrollLayout.addWidget(widget)
        widget.onSolo.connect(self.onSolo)
    
    # this function will be called when the solo signal is emitted
    def onSolo(self, value):
        lightWidgets = self.findChildren(LightWidget)
        
        for widget in lightWidgets:
            if widget != self.sender():
                widget.disableLight(value)



#
# Each time you click "Create" (add light):

# Creates a new Maya light node (e.g., pointLight, spotLight, etc.).
# Creates a new LightWidget instance for that light node.
# Adds the LightWidget to the UI, so you can control that specific light.
# So, every light in your scene gets its own LightWidget in the manager.
#
class LightWidget(QtWidgets.QWidget):

    onSolo = Signal(bool)

    def __init__(self, light):
        super(LightWidget, self).__init__()
        # if light is a string, convert it to a PyNode
        if isinstance(light, str):
            light = pm.PyNode(light)
        if isinstance(light, pm.nodetypes.Transform):
            light = light.getShape()
            
        self.light = light
        self.buildUI()
    
    def buildUI(self):
        layout = QtWidgets.QGridLayout(self)
        self.name = QtWidgets.QCheckBox(str((self.light).getTransform()))
        # same as cmds.getAttr('%s.visibility' % self.light)
        self.name.setChecked(self.light.visibility.get())
        # lambda lets us call functions at a later time (similar to partial)
        # can take inputs when they're called, running logic too
        # lambda accepts the true/false toggles value and uses it inside its function
        # self.light only refers to the shape node, not the transform node
        # so we need to get the transform node using getTransform()
        self.name.toggled.connect(lambda val : self.light.getTransform().visibility.set(val))
        layout.addWidget(self.name, 0, 0)

        # button to SOLO a light
        soloBtn = QtWidgets.QPushButton('SOLO')
        soloBtn.setCheckable(True)
        # anytime the solo button is toggles, it'll trigger the lambda 
        # that will emit the onSolo signal using the value the lambda got
        soloBtn.toggled.connect(lambda val : self.onSolo.emit(val))
        layout.addWidget(soloBtn, 0, 1)

        deleteBtn = QtWidgets.QPushButton('X')
        deleteBtn.clicked.connect(self.deleteLight)
        deleteBtn.setMaximumWidth(20)
        layout.addWidget(deleteBtn, 0, 2)

        intensity = QtWidgets.QSlider(QtCore.Qt.Horizontal)
        intensity.setMinimum(1)
        intensity.setMaximum(1000)
        intensity.setValue(self.light.intensity.get())
        intensity.valueChanged.connect(lambda val : self.light.intensity.set(val))
        layout.addWidget(intensity, 1, 0, 1, 2)

        self.colorBtn = QtWidgets.QPushButton()
        self.colorBtn.setMaximumWidth(20)
        self.colorBtn.setMaximumHeight(20)
        self.setButtonColor()
        self.colorBtn.clicked.connect(self.setColor)
        layout.addWidget(self.colorBtn, 1, 2)


    def setButtonColor(self, color=None):
        if not color:
            color = self.light.color.get()
        
        # assertion of RGB. if not true, raises error
        assert len(color) == 3, "You must provide a list of 3 colors"

        # for each value in color (there are 3 ), multiply by 255 to convert it to RGB
        r, g, b = [c*255 for c in color]

        self.colorBtn.setStyleSheet('background-color: rgba(%s, %s, %s, 1.0)' % (r, g, b))


    
    def setColor(self):
        lightColor = self.light.color.get()
        color = pm.colorEditor(rgbValue = lightColor)
        # unfortunately, Maya gives color as a string of rgb values, so we need to convert it to a list
        
        r, g, b, a = [float(c) for c in color.split()]
        color = [r, g, b]

        self.light.color.set(color)
        self.setButtonColor(color)




    def disableLight(self, value):
        self.name.setChecked(not value)
    
    def deleteLight(self):
        self.setParent(None)
        self.setVisible(False)
        self.deleteLater()

        pm.delete(self.light.getTransform())


        






        