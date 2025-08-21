import pprint
from conLibrary import controllerLibrary
import importlib
importlib.reload(controllerLibrary)
from Qt import QtWidgets, QtCore, QtGui
from maya import cmds

"""
With the Controller Library complete, there's still more that you can do to improve it if you like:

If a controller has no icon, it currently looks out of place in our UI. 
You could have a default image that is displayed when there is no screenshot.

Controllers are simply loaded into the scene. 
It might be nice if they are positioned to any currently selected object in the scene. 
You could do this by constraining them after loading them, and then delete the constraint.
    
If I save a controller with the same name as an existing one, it just overwrites it. You could check if there is a controller with that name already and provide a warning to the user if there is.
"""

class ControllerLibraryUI(QtWidgets.QDialog):
    """Controller Library UI 
    A dialog that lets us save and import controllers

    """
    def __init__(self):
        super(ControllerLibraryUI, self).__init__() 

        self.setWindowTitle("Controller Library UI")
        # library variable points to an instance of out controller library
        self.library = controllerLibrary.ControllerLibrary()
        # every time we create an instance of this class, we want to build ui and populate the library
        self.buildUI()
        self.populate()

    def buildUI(self):
        print("Building UI")
        # master layout
        # vertical box layout, apply to self
        layout = QtWidgets.QVBoxLayout(self)

        saveWidget = QtWidgets.QWidget()
        # horizontal box layout, apply to saveWidget
        saveLayout = QtWidgets.QHBoxLayout(saveWidget)
        layout.addWidget(saveWidget)

        
        self.saveNameField = QtWidgets.QLineEdit()
        saveLayout.addWidget(self.saveNameField)

        saveBtn = QtWidgets.QPushButton("Save")
        saveBtn.clicked.connect(self.save)
        saveLayout.addWidget(saveBtn)

        # list widget
        # these are parameters for image thumbnail size
        size = 64
        buffer = 12
        self.listWidget = QtWidgets.QListWidget()
        self.listWidget.setViewMode(QtWidgets.QListView.IconMode)
        self.listWidget.setIconSize(QtCore.QSize(size, size))
        self.listWidget.setResizeMode(QtWidgets.QListView.Adjust)
        self.listWidget.setGridSize(QtCore.QSize(size+buffer, size+buffer))
        layout.addWidget(self.listWidget)


        # child widget to hold all buttons at the bottom
        btnWidget = QtWidgets.QWidget()
        btnLayout = QtWidgets.QHBoxLayout(btnWidget)
        layout.addWidget(btnWidget)

        importBtn = QtWidgets.QPushButton("Import")
        importBtn.clicked.connect(self.load)
        btnLayout.addWidget(importBtn)

        refreshBtn = QtWidgets.QPushButton("Refresh")
        # no parentheses after populate, because we want to connect the signal to the function, not call it immediately
        refreshBtn.clicked.connect(self.populate)
        btnLayout.addWidget(refreshBtn)
        

        closeBtn = QtWidgets.QPushButton("Close")
        # when close btn clicked, connect the clicked signal to the close slot/function of this dialog
        # close method is alr defined in QtWidgets.QDialog
        closeBtn.clicked.connect(self.close)
        btnLayout.addWidget(closeBtn)


    def populate(self):
        """clears list widget to populate it with items from the library.
        """
        self.listWidget.clear()
        print("Populating")
        self.library.find()

        for name, info in self.library.items():
            item = QtWidgets.QListWidgetItem(name)

            self.listWidget.addItem(item)

            screenshot = info.get("screenshot")
            if screenshot:
                icon = QtGui.QIcon(screenshot)
                item.setIcon(icon)

            item.setToolTip(pprint.pformat(info))
    
    def load(self):
        """loads currently selected item in the list widget.
        """
        currentItem = self.listWidget.currentItem()
        if not currentItem:
            return
        name  = currentItem.text()
        self.library.load(name)
    
    def save(self):
        """saves the current selection in the saveNameField to the library.
        """
        name = self.saveNameField.text()
        if not name.strip():
            cmds.warning("You must give a name!")
            return
        self.library.save(name)
        self.populate()
        self.saveNameField.setText('')


def showUI():
    """ 
    Show and returns a handle tothe Controller Library UI.
    """
    ui = ControllerLibraryUI()
    ui.show()
    return ui


