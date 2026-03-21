import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'dart:convert';
import '../../constants/constants.dart' as cst;
import 'package:intl/intl.dart';
import '../../api/hivebox/hive_box_api.dart' as hb;

class ModificarUsuario extends StatefulWidget {
  final Map<String, dynamic> user;

  ModificarUsuario({required this.user});

  @override
  _ModificarUsuarioState createState() => _ModificarUsuarioState();
}

class _ModificarUsuarioState extends State<ModificarUsuario> {
  final _formKey = GlobalKey<FormState>();
  late TextEditingController _nombreController;
  late TextEditingController _apellidosController;
  late TextEditingController _dniController;
  late TextEditingController _fechaNacimientoController;
  late TextEditingController _emailController;
  late TextEditingController _hogarController;
  late int _tipo;

  @override
  void initState() {
    super.initState();
    _nombreController = TextEditingController(text: widget.user['nombre']);
    _apellidosController = TextEditingController(text: widget.user['apellidos']);
    _dniController = TextEditingController(text: widget.user['dni']);
    _fechaNacimientoController = TextEditingController(text: widget.user['fecha_nacimiento']);
    _emailController = TextEditingController(text: widget.user['email']);
    _hogarController = TextEditingController(text: widget.user['hogar'].toString());
    _tipo = widget.user['tipo'];
  }

  @override
  void dispose() {
    _nombreController.dispose();
    _apellidosController.dispose();
    _dniController.dispose();
    _fechaNacimientoController.dispose();
    _emailController.dispose();
    _hogarController.dispose();
    super.dispose();
  }

  Future<void> _selectDate(BuildContext context, TextEditingController controller) async {
    DateTime? pickedDate = await showDatePicker(
      context: context,
      initialDate: DateTime.now(),
      firstDate: DateTime(1900),
      lastDate: DateTime(2100),
    );
    if (pickedDate != null) {
      setState(() {
        controller.text = DateFormat('yyyy-MM-dd').format(pickedDate);
      });
    }
  }

  Future<void> _guardarCambios() async {
    if (_formKey.currentState!.validate()) {
      final userId = widget.user['id'];
      if (userId == null) {
        print('Error: El ID del usuario es nulo.');
        return;
      }

      final uri = '${cst.uriBase}users/auth/wrap-update/$userId/';
      final body = jsonEncode({
        "email": _emailController.text,
        "profile": {
          "nombre": _nombreController.text,
          "apellidos": _apellidosController.text,
          "dni_nie_pasaporte": _dniController.text,
          "fecha_nacimiento": _fechaNacimientoController.text,
          "hogar": int.parse(_hogarController.text),
          "tipo": _tipo,
        }
      });

      String token = await hb.getFromBox(
          boxName: cst.tokenBoxName, key: cst.accessKey);
      if (token.isEmpty) {
        throw Exception('Error: Missing access token.');
      }

      try {
        final response = await http.patch(
          Uri.parse(uri),
          headers: {
            'Content-Type': 'application/json',
            cst.authHeader: '${cst.authTokenType} $token'
          },
          body: body,
        );

        if (response.statusCode == 200) {
          print('Usuario actualizado correctamente');
          Navigator.of(context).pop(true);
        } else {
          final responseBody = jsonDecode(response.body);

          if (responseBody['error'] == 'NIF/DNI is required.') {
            _mostrarError(
              'Por favor, introduce un DNI/NIE',
              TextStyle(
                fontFamily: 'Poppins',
                fontSize: 16,
                fontWeight: FontWeight.w300,
                color: Colors.black,
              ),
              TextAlign.center,
            );
          } else if (responseBody['error'] == 'Invalid NIF/DNI format.') {
            _mostrarError(
              'DNI inválido.\nPor favor, introduzca un DNI válido',
              TextStyle(
                fontFamily: 'Poppins',
                fontSize: 16,
                fontWeight: FontWeight.w300,
                color: Colors.black,
              ),
              TextAlign.center,
            );
          } else if (responseBody['error'] == 'NIF/DNI contains invalid characters.') {
            _mostrarError(
              'El DNI contiene caracteres inválidos.\nPor favor, introduzca un DNI válido',
              TextStyle(
                fontFamily: 'Poppins',
                fontSize: 16,
                fontWeight: FontWeight.w300,
                color: Colors.black,
              ),
              TextAlign.center,
            );
          } else if (responseBody['error'] == 'Invalid NIF/DNI control letter.') {
            _mostrarError(
              'El DNI contiene una letra de control inválida.\nPor favor, introduzca un DNI válido',
              TextStyle(
                fontFamily: 'Poppins',
                fontSize: 16,
                fontWeight: FontWeight.w300,
                color: Colors.black,
              ),
              TextAlign.center,
            );
          } else {
            _mostrarError('Error al actualizar usuario: ${response.body}');
          }
        }
      } catch (e) {
        print('Error de red: $e');
      }
    }
  }

  Widget _buildTextField(String label, TextEditingController controller, bool isRequired) {
    return TextFormField(
      controller: controller,
      style: TextStyle(
        color: Colors.black,
        fontFamily: 'Poppins',
        fontSize: 16,
        fontWeight: FontWeight.w300,
      ),
      decoration: InputDecoration(
        labelText: label,
        labelStyle: TextStyle(
          fontFamily: 'Poppins',
          color: Color(0xff2d3f69),
          fontSize: 22,
          fontWeight: FontWeight.w400,
        ),
      ),
      validator: (value) {
        if (isRequired && (value == null || value.isEmpty)) {
          return 'Por favor, ingrese ${label.toLowerCase()}';
        }
        return null;
      },
    );
  }

  void _mostrarError(String mensaje, [TextStyle? estilo, TextAlign? alineacion]) {
    showDialog(
      context: context,
      builder: (BuildContext context) {
        return AlertDialog(
          title: Text(
            'Error',
            textAlign: TextAlign.center,
            style: TextStyle(
              fontSize: 18,
              fontWeight: FontWeight.bold,
              fontFamily: 'Poppins',
              color: Color(0xff2d3f69),
            ),
          ),
          content: Text(
            mensaje,
            textAlign: alineacion ?? TextAlign.start,
            style: estilo,
          ),
          actions: [
            TextButton(
              onPressed: () {
                Navigator.of(context).pop();
              },
              child: Text('Aceptar'),
            ),
          ],
        );
      },
    );
  }

  Widget _buildDateField(String label, TextEditingController controller, bool isRequired) {
    return TextFormField(
      controller: controller,
      style: TextStyle(
        color: Colors.black,
        fontFamily: 'Poppins',
        fontSize: 16,
        fontWeight: FontWeight.w300,
      ),
      decoration: InputDecoration(
        labelText: label,
        labelStyle: TextStyle(
          fontFamily: 'Poppins',
          color: Color(0xff2d3f69),
          fontSize: 22,
          fontWeight: FontWeight.w400,
        ),
      ),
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

  Widget _buildDropdownField(String label, int value, List<int> items, void Function(int?)? onChanged) {
    return DropdownButtonFormField<int>(
      value: value,
      decoration: InputDecoration(
        labelText: label,
        labelStyle: TextStyle(
          fontFamily: 'Poppins',
          color: Color(0xff2d3f69),
          fontSize: 22,
          fontWeight: FontWeight.w400,
        ),
      ),
      onChanged: onChanged,
      items: items.map((item) {
        return DropdownMenuItem(
          child: Text(
            item == 0 ? 'Alumno' : 'Profesor',
            style: TextStyle(
              color: Colors.black,
              fontFamily: 'Poppins',
              fontSize: 16,
              fontWeight: FontWeight.w300,
            ),
          ),
          value: item,
        );
      }).toList(),
    );
  }

  Widget _buildDropdownFieldHogar(TextEditingController controller) {
    int currentValue = 0;
    try {
      currentValue = int.parse(controller.text);
    } catch (_) {
      currentValue = 0;
    }

    return DropdownButtonFormField<int>(
      value: currentValue,
      decoration: InputDecoration(
        labelText: 'Hogar',
        labelStyle: TextStyle(
          fontFamily: 'Poppins',
          color: Color(0xff2d3f69),
          fontSize: 22,
          fontWeight: FontWeight.w400,
        ),
      ),
      onChanged: (int? newValue) {
        setState(() {
          controller.text = (newValue ?? 0).toString();
        });
      },
      items: [
        DropdownMenuItem(
          child: Text('Pili Bergé', style: TextStyle(color: Colors.black, fontFamily: 'Poppins', fontSize: 16, fontWeight: FontWeight.w300)),
          value: 0,
        ),
        DropdownMenuItem(
          child: Text('Mechu Herrero', style: TextStyle(color: Colors.black, fontFamily: 'Poppins', fontSize: 16, fontWeight: FontWeight.w300)),
          value: 1,
        ),
      ],
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text(
          'Modificar Usuario',
          style: TextStyle(
            fontFamily: 'Poppins',
            fontWeight: FontWeight.bold,
            color: Colors.white,
          ),
        ),
        centerTitle: true,
        backgroundColor: const Color(0xff2d3f69),
        iconTheme: IconThemeData(
          color: Colors.white,
        ),
      ),
      body: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Form(
          key: _formKey,
          child: ListView(
            children: [
              _buildTextField("Nombre", _nombreController, true),
              SizedBox(height: 10),
              _buildTextField("Apellidos", _apellidosController, true),
              SizedBox(height: 10),
              _buildTextField("DNI/NIE", _dniController, true),
              SizedBox(height: 10),
              _buildDateField("Fecha de nacimiento", _fechaNacimientoController, true),
              SizedBox(height: 10),
              _buildTextField("Email", _emailController, true),
              SizedBox(height: 10),
              _buildDropdownFieldHogar(_hogarController),
              SizedBox(height: 10),
              _buildDropdownField(
                "Tipo",
                _tipo,
                [0, 1],
                    (value) {
                  setState(() {
                    _tipo = value!;
                  });
                },
              ),
              SizedBox(height: 20),
              ElevatedButton(
                onPressed: () {
                  showDialog(
                    context: context,
                    builder: (BuildContext context) {
                      return AlertDialog(
                        title: Text(
                          'Confirmación',
                          textAlign: TextAlign.center,
                          style: TextStyle(
                            fontFamily: 'Poppins',
                            fontSize: 20,
                            fontWeight: FontWeight.bold,
                            color: Color(0xff2d3f69),
                          ),
                        ),
                        content: Text(
                          '¿Está seguro de que quiere modificar el usuario?',
                          textAlign: TextAlign.center,
                          style: TextStyle(
                            fontFamily: 'Poppins',
                            fontSize: 16,
                            fontWeight: FontWeight.w300,
                            color: Colors.black,
                          ),
                        ),
                        actions: [
                          Row(
                            mainAxisAlignment: MainAxisAlignment.spaceBetween,
                            children: [
                              TextButton(
                                onPressed: () {
                                  Navigator.of(context).pop();
                                  _guardarCambios();
                                },
                                child: Text('Aceptar'),
                                style: ElevatedButton.styleFrom(
                                  backgroundColor: const Color(0xff2d3f69),
                                  foregroundColor: Colors.white,
                                ),
                              ),
                              TextButton(
                                onPressed: () {
                                  Navigator.of(context).pop(true);
                                },
                                child: Text('Cancelar'),
                              ),
                            ],
                          ),
                        ],
                      );
                    },
                  );
                },
                child: Text('Modificar Usuario'),
                style: ElevatedButton.styleFrom(
                  backgroundColor: const Color(0xff2d3f69),
                  foregroundColor: Colors.white,
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}