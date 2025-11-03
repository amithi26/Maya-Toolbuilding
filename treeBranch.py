from maya import cmds
import random
import math

# Handle different Qt versions across Maya versions
try:
    from PySide6 import QtWidgets, QtCore
except ImportError:
    try:
        from PySide2 import QtWidgets, QtCore
    except ImportError:
        try:
            from PySide import QtGui as QtWidgets, QtCore
            # For older PySide, QtWidgets is actually QtGui
        except ImportError:
            raise ImportError("No Qt bindings found. Please check your Maya installation.")

class TreeBranch(object):
    """
    Tree branch object for procedural tree branches
    """
    
    def __init__(self):
        self.transform = None
        self.branches = []
        self.trunk_curve = None
        
    def createBranch(self, length = 5.0, segments = 8, thickness = 0.5, taper = 0.8, 
                    branch_count = 3, branch_angle = 45, randomness = 0.3):
        """
        Create a procedural tree branch
        
        Args:
            length: Total length of the main branch
            segments: Number of segments in each branch
            thickness: Starting thickness of the branch
            taper: How much the branch tapers (0.0-1.0)
            branch_count: Number of sub-branches
            branch_angle: Angle of sub-branches in degrees
            randomness: Amount of random variation (0.0-1.0)
        """
        
        # main branch with cylinder
        branch_name = cmds.polyCylinder(
            height=length,
            radius=thickness,
            subdivisionsAxis=8,
            subdivisionsHeight=segments,
            name='treeBranch_main'
        )[0]
        
        # move to origin, rotate to grow upward
        cmds.move(0, length/2, 0, branch_name)
        
        # group for the entire tree
        tree_group = cmds.group(branch_name, name='tree_system')
        self.transform = tree_group
        
        self._applyTaper(branch_name, taper, segments)
        
        # main branch
        if randomness > 0:
            self._addRandomness(branch_name, randomness, segments)
        
        self._createSubBranches(
            branch_name, length, thickness, taper, 
            branch_count, branch_angle, randomness, segments
        )
        
        # Clear selection at the end
        cmds.select(clear=True)
        
        return tree_group
    
    def _applyTaper(self, branch, taper_amount, segments):
        """
        Args:
        branch: object to taper
        taper_amount: amount to taper (0.0-1.0)
        segments: number of segments in the branch
        Apply tapering effect to branch
        """
        for i in range(segments + 1):
            # taper factor (1.0 at base, taper_amount at tip)
            factor = 1.0 - (1.0 - taper_amount) * (i / float(segments))
            
            # select vertex ring and scale it
            vtx_ring = '%s.vtx[%d:%d]' % (branch, i*8, (i*8)+7)
            cmds.select(vtx_ring)
            cmds.scale(factor, 1, factor, relative=True)
        
        # Clear selection after processing this branch
        cmds.select(clear=True)
    
    def _addRandomness(self, branch, randomness, segments):
        """
        Add random variation to branch shape
        Args:
        branch: object to modify
        randomness: amount of randomness to apply (0.0-1.0)  
        segments: number of segments in the branch
        """
        for i in range(1, segments):  # skiping first and last
            # Random offset
            offset_x = (random.random() - 0.5) * randomness
            offset_z = (random.random() - 0.5) * randomness
            
            # select vertex ring and move vertices
            vtx_ring = '%s.vtx[%d:%d]' % (branch, i*8, (i*8)+7)
            cmds.select(vtx_ring)
            cmds.move(offset_x, 0, offset_z, relative=True)
        
        # Clear selection after processing this branch
        cmds.select(clear=True)
    
    def _createSubBranches(self, parent_branch, parent_length, parent_thickness, 
                          taper, branch_count, branch_angle, randomness, segments):
        """
        Create sub-branches along the main branch
        Args:
        parent_branch: main branch object
        parent_length: length of the main branch
        parent_thickness: thickness of the main branch
        taper: taper amount for subbranches
        branch_count: number of subbranches to create
        branch_angle: angle of subbranches in degrees
        randomness: amount of randomness to apply to subbranches
        segments: number of segments in subbranches

        """
        
        for i in range(branch_count):
            # Calculate position along parent branch (avoid base and tip)
            position_factor = 0.3 + (0.4 * i / max(1, branch_count - 1))
            branch_height = parent_length * position_factor
            
            # Calculate sub-branch properties
            sub_length = parent_length * (0.4 + random.random() * 0.3)
            sub_thickness = parent_thickness * (0.5 + random.random() * 0.3)
            
            # Create sub-branch
            sub_branch = cmds.polyCylinder(
                height=sub_length,
                radius=sub_thickness,
                subdivisionsAxis=6,
                subdivisionsHeight=max(3, segments//2),
                name='treeBranch_sub_%d' % i
            )[0]
            
            # Position sub-branch
            angle = branch_angle + (random.random() - 0.5) * 30  # Random angle variation
            rotation_y = i * (360.0 / branch_count) + random.random() * 60
            
            cmds.move(0, branch_height, 0, sub_branch)
            cmds.rotate(angle, rotation_y, 0, sub_branch)
            cmds.move(0, sub_length/2, 0, sub_branch, relative=True, objectSpace=True)
            
            # Apply taper and randomness to sub-branch
            self._applyTaper(sub_branch, taper, max(3, segments//2))
            if randomness > 0:
                self._addRandomness(sub_branch, randomness * 0.7, max(3, segments//2))
            
            # Parent to tree group
            cmds.parent(sub_branch, self.transform)
            self.branches.append(sub_branch)
    
   
    def modifyBranch(self, length=5.0, segments=8, thickness=0.5, taper=0.8,
                    branch_count=3, branch_angle=45, randomness=0.3):
        """
        Modifies existing branch by recreating it
        Args:
            length: Total length of the main branch
            segments: Number of segments in each branch
            thickness: Starting thickness of the branch
            taper: How much the branch tapers (0.0-1.0)
            branch_count: Number of subbranches
            branch_angle: Angle of subbranches in degrees
            randomness: Amount of random variation (0.0-1.0)
        """
        if self.transform and cmds.objExists(self.transform):
            cmds.delete(self.transform)
        
        self.branches = []
        return self.createBranch(length, segments, thickness, taper,
                               branch_count, branch_angle, randomness)


class TreeBranchGeneratorUI(QtWidgets.QWidget):
    """
    PyQt UI for the tree branch generator
    """
    
    def __init__(self):
        super(TreeBranchGeneratorUI, self).__init__()
        self.tree = TreeBranch()
        self.setupUI()
        
    def setupUI(self):
        self.setWindowTitle("Tree Branch Generator")
        self.setMinimumSize(300, 500)
        
        # Main layout
        layout = QtWidgets.QVBoxLayout()
        self.setLayout(layout)
        
        # Title
        title = QtWidgets.QLabel("Tree Branch Generator")
        title.setStyleSheet("font-size: 16px; font-weight: bold; margin: 10px;")
        layout.addWidget(title)
        
        # Parameters group
        params_group = QtWidgets.QGroupBox("Branch Parameters")
        params_layout = QtWidgets.QFormLayout()
        params_group.setLayout(params_layout)
        layout.addWidget(params_group)
        
        # Length slider
        self.length_slider = QtWidgets.QSlider(QtCore.Qt.Horizontal)
        self.length_slider.setRange(10, 200)  # 1.0 to 20.0
        self.length_slider.setValue(50)  # 5.0
        self.length_label = QtWidgets.QLabel("5.0")
        length_widget = QtWidgets.QWidget()
        length_layout = QtWidgets.QHBoxLayout()
        length_layout.addWidget(self.length_slider)
        length_layout.addWidget(self.length_label)
        length_widget.setLayout(length_layout)
        params_layout.addRow("Length:", length_widget)
        
        # Segments slider
        self.segments_slider = QtWidgets.QSlider(QtCore.Qt.Horizontal)
        self.segments_slider.setRange(4, 20)
        self.segments_slider.setValue(8)
        self.segments_label = QtWidgets.QLabel("8")
        segments_widget = QtWidgets.QWidget()
        segments_layout = QtWidgets.QHBoxLayout()
        segments_layout.addWidget(self.segments_slider)
        segments_layout.addWidget(self.segments_label)
        segments_widget.setLayout(segments_layout)
        params_layout.addRow("Segments:", segments_widget)
        
        # Thickness slider
        self.thickness_slider = QtWidgets.QSlider(QtCore.Qt.Horizontal)
        self.thickness_slider.setRange(10, 200)  # 0.1 to 2.0
        self.thickness_slider.setValue(50)  # 0.5
        self.thickness_label = QtWidgets.QLabel("0.5")
        thickness_widget = QtWidgets.QWidget()
        thickness_layout = QtWidgets.QHBoxLayout()
        thickness_layout.addWidget(self.thickness_slider)
        thickness_layout.addWidget(self.thickness_label)
        thickness_widget.setLayout(thickness_layout)
        params_layout.addRow("Thickness:", thickness_widget)
        
        # Taper slider
        self.taper_slider = QtWidgets.QSlider(QtCore.Qt.Horizontal)
        self.taper_slider.setRange(20, 100)  # 0.2 to 1.0
        self.taper_slider.setValue(80)  # 0.8
        self.taper_label = QtWidgets.QLabel("0.8")
        taper_widget = QtWidgets.QWidget()
        taper_layout = QtWidgets.QHBoxLayout()
        taper_layout.addWidget(self.taper_slider)
        taper_layout.addWidget(self.taper_label)
        taper_widget.setLayout(taper_layout)
        params_layout.addRow("Taper:", taper_widget)
        
        # Branch Count slider
        self.branch_count_slider = QtWidgets.QSlider(QtCore.Qt.Horizontal)
        self.branch_count_slider.setRange(0, 8)
        self.branch_count_slider.setValue(3)
        self.branch_count_label = QtWidgets.QLabel("3")
        branch_count_widget = QtWidgets.QWidget()
        branch_count_layout = QtWidgets.QHBoxLayout()
        branch_count_layout.addWidget(self.branch_count_slider)
        branch_count_layout.addWidget(self.branch_count_label)
        branch_count_widget.setLayout(branch_count_layout)
        params_layout.addRow("Sub-branches:", branch_count_widget)
        
        # Branch Angle slider
        self.branch_angle_slider = QtWidgets.QSlider(QtCore.Qt.Horizontal)
        self.branch_angle_slider.setRange(10, 90)
        self.branch_angle_slider.setValue(45)
        self.branch_angle_label = QtWidgets.QLabel("45")
        branch_angle_widget = QtWidgets.QWidget()
        branch_angle_layout = QtWidgets.QHBoxLayout()
        branch_angle_layout.addWidget(self.branch_angle_slider)
        branch_angle_layout.addWidget(self.branch_angle_label)
        branch_angle_widget.setLayout(branch_angle_layout)
        params_layout.addRow("Branch Angle:", branch_angle_widget)
        
        # Randomness slider
        self.randomness_slider = QtWidgets.QSlider(QtCore.Qt.Horizontal)
        self.randomness_slider.setRange(0, 100)  # 0.0 to 1.0
        self.randomness_slider.setValue(30)  # 0.3
        self.randomness_label = QtWidgets.QLabel("0.3")
        randomness_widget = QtWidgets.QWidget()
        randomness_layout = QtWidgets.QHBoxLayout()
        randomness_layout.addWidget(self.randomness_slider)
        randomness_layout.addWidget(self.randomness_label)
        randomness_widget.setLayout(randomness_layout)
        params_layout.addRow("Randomness:", randomness_widget)
        
      
        
        # Buttons
        button_layout = QtWidgets.QHBoxLayout()
        layout.addLayout(button_layout)
        
        self.create_button = QtWidgets.QPushButton("Create Branch")
        self.update_button = QtWidgets.QPushButton("Update Branch")
        self.random_button = QtWidgets.QPushButton("Randomize")
        
        button_layout.addWidget(self.create_button)
        button_layout.addWidget(self.update_button)
        button_layout.addWidget(self.random_button)
        
        # Connect signals
        self.length_slider.valueChanged.connect(self.updateLengthLabel)
        self.segments_slider.valueChanged.connect(self.updateSegmentsLabel)
        self.thickness_slider.valueChanged.connect(self.updateThicknessLabel)
        self.taper_slider.valueChanged.connect(self.updateTaperLabel)
        self.branch_count_slider.valueChanged.connect(self.updateBranchCountLabel)
        self.branch_angle_slider.valueChanged.connect(self.updateBranchAngleLabel)
        self.randomness_slider.valueChanged.connect(self.updateRandomnessLabel)
        
        self.create_button.clicked.connect(self.createBranch)
        self.update_button.clicked.connect(self.updateBranch)
        self.random_button.clicked.connect(self.randomizeSettings)
        
        # Enable real-time updates
        for slider in [self.length_slider, self.segments_slider, self.thickness_slider,
                      self.taper_slider, self.branch_count_slider, self.branch_angle_slider,
                      self.randomness_slider]:
            slider.sliderReleased.connect(self.updateBranch)
    
    def updateLengthLabel(self, value):
        self.length_label.setText("%.1f" % (value / 10.0))
    
    def updateSegmentsLabel(self, value):
        self.segments_label.setText(str(value))
    
    def updateThicknessLabel(self, value):
        self.thickness_label.setText("%.1f" % (value / 100.0))
    
    def updateTaperLabel(self, value):
        self.taper_label.setText("%.1f" % (value / 100.0))
    
    def updateBranchCountLabel(self, value):
        self.branch_count_label.setText(str(value))
    
    def updateBranchAngleLabel(self, value):
        self.branch_angle_label.setText(str(value))
    
    def updateRandomnessLabel(self, value):
        self.randomness_label.setText("%.1f" % (value / 100.0))
    
    def getParameters(self):
        return {
            'length': self.length_slider.value() / 10.0,
            'segments': self.segments_slider.value(),
            'thickness': self.thickness_slider.value() / 100.0,
            'taper': self.taper_slider.value() / 100.0,
            'branch_count': self.branch_count_slider.value(),
            'branch_angle': self.branch_angle_slider.value(),
            'randomness': self.randomness_slider.value() / 100.0,
        }
    
    def createBranch(self):
        params = self.getParameters()
        self.tree.createBranch(**params)
        
    def updateBranch(self):
        if self.tree.transform:
            params = self.getParameters()
            self.tree.modifyBranch(**params)
    
    def randomizeSettings(self):
        self.length_slider.setValue(random.randint(30, 150))
        self.segments_slider.setValue(random.randint(5, 15))
        self.thickness_slider.setValue(random.randint(20, 120))
        self.taper_slider.setValue(random.randint(40, 95))
        self.branch_count_slider.setValue(random.randint(2, 6))
        self.branch_angle_slider.setValue(random.randint(20, 70))
        self.randomness_slider.setValue(random.randint(10, 70))
        self.updateBranch()
    


# Show UI function
def showTreeBranchGenerator():
    """Show the Tree Branch Generator UI"""
    global tree_branch_ui
    try:
        tree_branch_ui.close()
        tree_branch_ui.deleteLater()
    except:
        pass
    
    tree_branch_ui = TreeBranchGeneratorUI()
    tree_branch_ui.show()
    return tree_branch_ui

if __name__ == "__main__":
    showTreeBranchGenerator()