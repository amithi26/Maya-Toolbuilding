from maya import cmds

class Gear(object):
    """_summary_
    This is a gear object that lets us create and modify a gear

    Args:
        object (_type_): _description_
    """
    #self.variable makes it global

    # init method lets us set default values, and runs whenever a new instance of the Gear object is created
    def __init__(self):
        self.transform = None
        self.extrude = None
        self.constructor = None
    
    def createGear(self, teeth=10, length=0.3):
        spans = teeth * 2
        self.transform, self.constructor = cmds.polyPipe(subdivisionsAxis=spans)
        sideFaces = range(spans*2, spans*3, 2)
        cmds.select(clear=True)

        for face in sideFaces:
            cmds.select("%s.f[%s]" % (self.transform, face), add=True) # add parameter allows for multiselect
        self.extrude = cmds.polyExtrudeFacet(localTranslateZ = length)[0]
        


    def changeTeeth(self, teeth=10, length=0.3):
        spans = teeth * 2
        # Constructor is the instance/node of polypipe to be edited
        cmds.polyPipe(self.constructor, edit=True, subdivisionsAxis=spans)
        
        sideFaces = range(spans*2, spans*3, 2)
        faceNames = []


        for face in sideFaces:
            faceName = 'f[%s]' % (face) # convert indices of faces to be selected into string form to be fed into Maya's attribute system
            faceNames.append(faceName)

        # extrude is the polyExtrudeFacet node that was originally creates when gear teeth were extruded
        # this line updates ots inputComponents attribute of the pipe shape to reference the new faces  
        # Tells Maya these are the new faces to extrud e 
        # *faceNames: takes the list faceNames and passes each item as a seperate argument
        # cmds.setAttr(attrName, numItems, item1, item2, ..., type="componentList")

        cmds.setAttr('%s.inputComponents' % (self.extrude), len(faceNames), *faceNames, type = "componentList")
        
        # Updates existing extrusion operation, adjusting length
        cmds.polyExtrudeFacet(self.extrude, edit=True, ltz=length) # local translate z axis