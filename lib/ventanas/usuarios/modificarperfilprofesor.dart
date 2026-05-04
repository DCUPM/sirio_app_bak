import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'dart:convert';
import '../../constants/constants.dart' as cst;
import 'package:intl/intl.dart';
import '../../api/hivebox/hive_box_api.dart' as hb;


class ModificarProfesor extends StatefulWidget {
  final Map<String, dynamic> user;

  ModificarProfesor({required this.user});

  @override
  _ModificarProfesorState createState() => _ModificarProfesorState();
}

class _ModificarProfesorState extends State<ModificarProfesor> {
  final _formKey = GlobalKey<FormState>();
  late TextEditingController _nombreController;
  late TextEditingController _apellidosController;
  late TextEditingController _dniController;
  late TextEditingController _fechaNacimientoController;
  late TextEditingController _emailController;
  late int _hogarSelected;
  late int _tipo;

  @override
  void initState() {
    super.initState();
    _nombreController = TextEditingController(text: widget.user['profile']['nombre']);
    _apellidosController = TextEditingController(text: widget.user['profile']['apellidos']);
    _dniController = TextEditingController(text: widget.user['profile']['dni_nie_pasaporte']);
    _fechaNacimientoController = TextEditingController(text: widget.user['profile']['fecha_nacimiento']);
    _emailController = TextEditingController(text: widget.user['email']);
    _hogarSelected = int.tryParse(widget.user['profile']['hogar'].toString()) ?? 0;
    _tipo = widget.user['profile']['tipo'];
  }

  @override
  void dispose() {
    _nombreController.dispose();
    _apellidosController.dispose();
    _dniController.dispose();
    _fechaNacimientoController.dispose();
    _emailController.dispose();
    super.dispose();
  }


  Future<void> _guardarCambios() async {
    if (_formKey.currentState!.validate()) {
      final userId = widget.user['pk'];
      if (userId == null) {
        print('Error: El ID del usuario es nulo.');
        return;
      }

      String token = await hb.getFromBox(
          boxName: cst.tokenBoxName, key: cst.accessKey);
      if (token.isEmpty) {
        print('Error: Token de acceso faltante.');
        return;
      }

      final uri = '${cst.uriUpdateUser}$userId/';
      final body = jsonEncode({
        "email": _emailController.text,
          "profile": {
          "nombre": _nombreController.text,
          "apellidos": _apellidosController.text,
          "dni_nie_pasaporte": _dniController.text,
          "fecha_nacimiento": _fechaNacimientoController.text,
          "hogar": _hogarSelected,
          "tipo": _tipo,
        }
      });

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
          showDialog(
            context: context,
            builder: (BuildContext context) {
              return AlertDialog(
                title: Text(
                  'Éxito',
                  textAlign: TextAlign.center,
                  style: TextStyle(
                    fontFamily: 'Poppins',
                    fontWeight: FontWeight.bold,
                    fontSize: 18,
                    color: Color(0xff2d3f69),
                  ),
                ),
                content: Text(
                  'El usuario se ha modificado correctamente.',
                  textAlign: TextAlign.center,
                  style: TextStyle(
                    fontFamily: 'Poppins',
                    fontSize: 16,
                    fontWeight: FontWeight.w300,
                    color: Colors.black,
                  ),
                ),
                actions: [
                  TextButton(
                    onPressed: () {
                      Navigator.of(context).pop();
                      Navigator.of(context).pop(true);
                    },
                    child: Text('Aceptar'),
                  ),
                ],
              );
            },
          );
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
          }
          else if (responseBody['error'] == 'Invalid email: [\'Enter a valid email address.\']') {
            _mostrarError(
              'Email invalido. \nPor favor, introduzca un email válido',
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
    } else {
      print('Formulario no válido.');
    }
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

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text(
          'Modificar Perfil',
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
              _buildTextField("Fecha de nacimiento", _fechaNacimientoController, true),
              SizedBox(height: 10),
              _buildTextField("Email", _emailController, true),
              SizedBox(height: 10),
              DropdownButtonFormField<int>(
                value: _hogarSelected,
                decoration: InputDecoration(
                  labelText: "Hogar",
                  labelStyle: TextStyle(
                    fontFamily: 'Poppins',
                    color: Color(0xff2d3f69),
                    fontSize: 22,
                    fontWeight: FontWeight.w400,
                  ),
                ),
                items: [
                  DropdownMenuItem(
                    value: 0,
                    child: Text(
                      "Pili Bergé",
                      style: TextStyle(
                        fontFamily: 'Poppins',
                        fontSize: 16,
                        fontWeight: FontWeight.w300,
                        color: Colors.black,
                      ),
                    ),
                  ),
                  DropdownMenuItem(
                    value: 1,
                    child: Text(
                      "Mechu Herrero",
                      style: TextStyle(
                        fontFamily: 'Poppins',
                        fontSize: 16,
                        fontWeight: FontWeight.w300,
                        color: Colors.black,
                      ),
                    ),
                  ),
                ],
                onChanged: (value) {
                  setState(() {
                    _hogarSelected = value!;
                  });
                },
                validator: (value) {
                  if (value == null) {
                    return 'Por favor, seleccione un hogar';
                  }
                  return null;
                },
              ),
              SizedBox(height: 10),
              DropdownButtonFormField<int>(
                value: _tipo,
                decoration: InputDecoration(
                  labelText: "Tipo",
                  labelStyle: TextStyle(
                    fontFamily: 'Poppins',
                    color: Color(0xff2d3f69),
                    fontSize: 22,
                    fontWeight: FontWeight.w400,
                  ),
                ),
                items: [
                  DropdownMenuItem(
                    value: 0,
                    child: Text(
                      "Alumno",
                      style: TextStyle(
                        fontFamily: 'Poppins',
                        fontSize: 16,
                        fontWeight: FontWeight.w300,
                        color: Colors.black,
                      ),
                    ),
                  ),
                  DropdownMenuItem(
                    value: 1,
                    child: Text(
                      "Profesor",
                      style: TextStyle(
                        fontFamily: 'Poppins',
                        fontSize: 16,
                        fontWeight: FontWeight.w300,
                        color: Colors.black,
                      ),
                    ),
                  ),
                ],
                onChanged: (value) {
                  setState(() {
                    _tipo = value!;
                  });
                },
                validator: (value) {
                  if (value == null) {
                    return 'Por favor, seleccione un tipo';
                  }
                  return null;
                },
              ),
              SizedBox(height: 20),
              ElevatedButton(
                onPressed: () {
                  showDialog(
                    context: context,
                    builder: (BuildContext context) {
                      final _currentPasswordController = TextEditingController();
                      final _newPasswordController = TextEditingController();
                      final _confirmPasswordController = TextEditingController();

                      return AlertDialog(
                        title: Text(
                          'Modificar contraseña',
                          style: TextStyle(
                            fontFamily: 'Poppins',
                            fontWeight: FontWeight.bold,
                            fontSize: 18,
                            color: Color(0xff2d3f69),
                          ),
                        ),
                        content: Column(
                          mainAxisSize: MainAxisSize.min,
                          children: [
                            TextFormField(
                              controller: _currentPasswordController,
                              obscureText: true,
                              decoration: InputDecoration(labelText: 'Contraseña actual'),
                            ),
                            TextFormField(
                              controller: _newPasswordController,
                              obscureText: true,
                              decoration: InputDecoration(labelText: 'Nueva contraseña'),
                            ),
                            TextFormField(
                              controller: _confirmPasswordController,
                              obscureText: true,
                              decoration: InputDecoration(labelText: 'Confirma contraseña'),
                            ),
                          ],
                        ),
                        actions: [
                          Row(
                            mainAxisAlignment: MainAxisAlignment.spaceBetween,
                            children: [
                              ElevatedButton(
                                onPressed: () {
                                  print('Contraseña modificada');
                                  Navigator.of(context).pop();
                                },
                                child: Text('Guardar'),
                                style: ElevatedButton.styleFrom(
                                  backgroundColor: const Color(0xff2d3f69),
                                  foregroundColor: Colors.white,
                                ),
                              ),
                              TextButton(
                                onPressed: () {
                                  Navigator.of(context).pop();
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
                child: Text('Modificar Contraseña'),
                style: ElevatedButton.styleFrom(
                  backgroundColor: const Color(0xff2d3f69),
                  foregroundColor: Colors.white,
                ),
              ),
              SizedBox(height: 10),
              ElevatedButton(
                onPressed: () {
                  showDialog(
                    context: context,
                    builder: (BuildContext context) {
                      return AlertDialog(
                        title: Center(
                          child: Text(
                            'Confirmación',
                            style: TextStyle(
                              fontFamily: 'Poppins',
                              fontWeight: FontWeight.bold,
                              fontSize: 18,
                              color: Color(0xff2d3f69),
                            ),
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
                              ElevatedButton(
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
                                  Navigator.of(context).pop();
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