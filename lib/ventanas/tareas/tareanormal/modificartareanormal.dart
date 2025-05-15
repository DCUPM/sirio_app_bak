import 'package:flutter/material.dart';

class ModificarTareaNormal extends StatefulWidget {
  final Map<String, dynamic> task;

  ModificarTareaNormal({required this.task});

  @override
  _ModificarTareaNormalState createState() => _ModificarTareaNormalState();
}

class _ModificarTareaNormalState extends State<ModificarTareaNormal> {
  final _descripcionController = TextEditingController();
  String _periodicidad = "0";
  String _puntos = "0";

  @override
  void initState() {
    super.initState();
    _descripcionController.text = widget.task['cuerpo'] ?? '';
    _periodicidad = widget.task['periodicidad']?.toString() ?? "0";
    _puntos = widget.task['puntos']?.toString() ?? "0";
  }

  Future<void> _modifyTask(int taskId) async {
    // Lógica para modificar la tarea normal
    Navigator.of(context).pop(true); // Indica que se modificó correctamente
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text(
          'Modificar Tarea Normal',
          style: TextStyle(
            fontFamily: 'Poppins',
            fontWeight: FontWeight.bold,
            color: Colors.white,
          ),
        ),
        centerTitle: true,
        backgroundColor: const Color(0xff2d3f69),
        iconTheme: IconThemeData(
          color: Colors.white, // Flecha de retroceso en blanco
        ),
      ),
      body: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          children: [
            _buildTextField("Descripción", _descripcionController, true),
            _buildDropdownField(
              "Periodicidad",
              _periodicidad,
              ["0", "1", "2", "3"], // 0: Diaria, 1: Semanal, etc.
                  (String? newValue) {
                setState(() {
                  _periodicidad = newValue!;
                });
              },
            ),
            _buildDropdownField(
              "Puntos",
              _puntos,
              ["0", "1", "5", "10", "25", "50"],
                  (String? newValue) {
                setState(() {
                  _puntos = newValue!;
                });
              },
            ),
            SizedBox(height: 20),
            ElevatedButton(
              onPressed: () => _modifyTask(widget.task['id']),
              style: ElevatedButton.styleFrom(
                backgroundColor: Color(0xff2d3f69),
                foregroundColor: Colors.white,
              ),
              child: Text('Modificar tarea normal'),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildTextField(String label, TextEditingController controller, bool isRequired) {
    return TextFormField(
      controller: controller,
      decoration: InputDecoration(labelText: label),
      validator: (value) {
        if (isRequired && (value == null || value.isEmpty)) {
          return 'Por favor, ingrese ${label.toLowerCase()}';
        }
        return null;
      },
    );
  }

  Widget _buildDropdownField(String label, String value, List<String> items, void Function(String?)? onChanged) {
    return DropdownButtonFormField<String>(
      value: value,
      decoration: InputDecoration(labelText: label),
      onChanged: onChanged,
      items: items.map((item) {
        return DropdownMenuItem(
          child: Text(item),
          value: item,
        );
      }).toList(),
    );
  }
}