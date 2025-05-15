import 'package:flutter/material.dart';

class ModificarTareaEvento extends StatefulWidget {
  final Map<String, dynamic> task;

  ModificarTareaEvento({required this.task});

  @override
  _ModificarTareaEventoState createState() => _ModificarTareaEventoState();
}

class _ModificarTareaEventoState extends State<ModificarTareaEvento> {
  final _ubicacionController = TextEditingController();
  final _fechaInicioController = TextEditingController();
  final _fechaFinController = TextEditingController();
  final _limiteIntegrantesController = TextEditingController();
  String _puntos = "0";

  @override
  void initState() {
    super.initState();
    _ubicacionController.text = widget.task['ubicacion'] ?? '';
    _fechaInicioController.text = widget.task['fecha_inicio'] ?? '';
    _fechaFinController.text = widget.task['fecha_fin'] ?? '';
    _limiteIntegrantesController.text = widget.task['limite_integrantes']?.toString() ?? '';
    _puntos = widget.task['puntos']?.toString() ?? "0";
  }

  Future<void> _modifyTask(int taskId) async {
    // Lógica para modificar el evento
    Navigator.of(context).pop(true); // Indica que se modificó correctamente
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text(
          'Modificar Evento',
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
            _buildTextField("Ubicación", _ubicacionController, true),
            _buildDateField("Fecha de inicio", _fechaInicioController, true),
            _buildDateField("Fecha de fin", _fechaFinController, true),
            _buildTextField("Límite de integrantes", _limiteIntegrantesController, true),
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
              child: Text('Modificar evento'),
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

  Widget _buildDateField(String label, TextEditingController controller, bool isRequired) {
    return TextFormField(
      controller: controller,
      decoration: InputDecoration(labelText: label),
      readOnly: true,
      onTap: () => _selectDate(context, controller),
      validator: (value) {
        if (isRequired && (value == null || value.isEmpty)) {
          return 'Por favor, seleccione ${label.toLowerCase()}';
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

  Future<void> _selectDate(BuildContext context, TextEditingController controller) async {
    final DateTime? picked = await showDatePicker(
      context: context,
      initialDate: DateTime.now(),
      firstDate: DateTime(2000),
      lastDate: DateTime(2100),
    );
    if (picked != null) {
      setState(() {
        controller.text = picked.toIso8601String().split('T').first;
      });
    }
  }
}