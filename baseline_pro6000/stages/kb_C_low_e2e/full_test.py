import torch
from kernel import kernel_function
from problem import Model,get_init_inputs,get_inputs
def test_kernel():
    for seed in (42,123):
        torch.manual_seed(seed)
        model=Model(*get_init_inputs()).cuda().to(torch.bfloat16)
        x=get_inputs()[0].cuda().to(torch.bfloat16)
        with torch.no_grad():
            state={k:v.clone() for k,v in model.state_dict().items()}
            expected=model(x)
            got=kernel_function(x,state)
            assert got.shape==expected.shape and got.dtype==expected.dtype,(got.shape,got.dtype,expected.shape,expected.dtype)
            print('seed',seed,'max_diff',float((expected-got).abs().max()))
            torch.testing.assert_close(got,expected,atol=1e-2,rtol=1e-2)
    print('PASS')
    return True
if __name__=='__main__':test_kernel()
