from maya import cmds
def createGear(teeth=10, length=0.3):
    """"Docstring for createGear
    This function will create a gear with the given parameters
    :param teeth: The number of teeth to create
    :type teeth: 
    :param length: Length of the teeth
    :type length: 
    :return: A tuple of the transform constructor, and extrude node
    :rtype: tuple"""
    # Teeth are every alternate face, so spans * 2, 
    # where spans = number of side faces on the shape curve
    spans = teeth * 2
    
    # subdivision axis = number of faces around the ring = spans
    transform, constructor = cmds.polyPipe(subdivisionsAxis=spans)

    # A pipe shape in Maya is made up of multiple groups of faces:
    # Top cap ring, bottom cap ring, then side wall ring(what we want)...
    # Since number of spans is same for each group, we skip to the last group of # span faces
    # counting by 2 becayse we want to choose every OTHER face in the side ring
    sideFaces = range(spans*2, spans*3, 2)

    cmds.select(clear=True)
    for face in sideFaces:
        cmds.select("%s.f[%s]" % (transform, face), add=True) # add parameter allows for multiselect
    extrude = cmds.polyExtrudeFacet(localTranslateZ = length)[0]
    return transform, constructor, extrude


def changeTeeth(constructor, extrude, teeth=10, length=0.3):
    spans = teeth * 2
    # Constructor is instance/node of polypipe to be edited
    cmds.polyPipe(constructor, edit=True, subdivisionsAxis=spans)
    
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

    cmds.setAttr('%s.inputComponents' % (extrude), len(faceNames), *faceNames, type = "componentList")
    
    # Updates existing extrusion operation, adjusting length
    cmds.polyExtrudeFacet(extrude, edit=True, ltz=length) # local translate z axis